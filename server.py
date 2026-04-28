"""
OpenClaw WebSocket Server — Miniverso
Recebe: { event:'chat', id, npc, player_msg, npc_context }
Retorna: { event:'reply', id, text }

Modo scripted (sem LLM): personas.py
Modo LLM: define ANTHROPIC_API_KEY no ambiente → usa Claude
"""
import asyncio
import json
import logging
import os
import sys

import websockets

from personas import scripted_reply

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
log = logging.getLogger('openclaw')

PORT = int(os.environ.get('PORT', 3001))
ANTHROPIC_API_KEY = os.environ.get('ANTHROPIC_API_KEY', '')
LLM_MODEL         = os.environ.get('LLM_MODEL', 'claude-haiku-4-5-20251001')

# ── LLM (opcional) ──────────────────────────────────────────────────────────

async def llm_reply(npc_name: str, player_msg: str, npc_context: dict, history: list) -> str:
    try:
        import anthropic
        from personas import PERSONAS
        p = PERSONAS.get(npc_name, {})
        role_desc = p.get('role', 'habitante da cidade')
        system = (
            f"Você é {npc_name}, {role_desc} no jogo Miniverso. "
            f"Responda sempre em português brasileiro, de forma curta (1-3 frases), "
            f"no estilo do personagem. Contexto atual: {json.dumps(npc_context, ensure_ascii=False)}."
        )
        messages = []
        for h in history[-6:]:  # últimas 3 trocas
            messages.append({'role': h['role'], 'content': h['content']})
        messages.append({'role': 'user', 'content': player_msg})

        client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        resp = client.messages.create(
            model=LLM_MODEL,
            max_tokens=256,
            system=system,
            messages=messages,
        )
        return resp.content[0].text.strip()
    except Exception as e:
        log.warning(f'LLM error ({e}), usando scripted fallback')
        return scripted_reply(npc_name, player_msg)


# ── Handler principal ────────────────────────────────────────────────────────

async def handler(websocket):
    addr = websocket.remote_address
    log.info(f'Conexão de {addr}')
    history: dict[str, list] = {}  # por NPC

    try:
        async for raw in websocket:
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                continue

            if data.get('event') != 'chat':
                continue

            msg_id      = data.get('id', 0)
            npc         = data.get('npc', '').strip()
            player_msg  = data.get('player_msg', '').strip()
            npc_context = data.get('npc_context', {})

            if not player_msg:
                continue

            log.info(f'[{npc}] << {player_msg[:80]}')

            if ANTHROPIC_API_KEY:
                hist = history.setdefault(npc, [])
                text = await llm_reply(npc, player_msg, npc_context, hist)
                hist.append({'role': 'user',      'content': player_msg})
                hist.append({'role': 'assistant', 'content': text})
            else:
                text = scripted_reply(npc, player_msg)

            log.info(f'[{npc}] >> {text[:80]}')
            await websocket.send(json.dumps({'event': 'reply', 'id': msg_id, 'text': text}))

    except websockets.exceptions.ConnectionClosedOK:
        pass
    except Exception as e:
        log.error(f'Erro no handler: {e}')
    finally:
        log.info(f'Desconectado: {addr}')


# ── Entry point ──────────────────────────────────────────────────────────────

async def main():
    mode = 'LLM (Claude)' if ANTHROPIC_API_KEY else 'scripted (sem API key)'
    log.info(f'OpenClaw iniciando na porta {PORT} — modo: {mode}')
    async with websockets.serve(handler, '0.0.0.0', PORT):
        await asyncio.Future()  # roda para sempre

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log.info('Servidor encerrado.')
