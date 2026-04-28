"""
OpenClaw WebSocket Server — Miniverso
Recebe: { event:'chat', id, npc, player_msg, npc_context }
Retorna: { event:'reply', id, text }

Sem ANTHROPIC_API_KEY → respostas scripted
Com ANTHROPIC_API_KEY  → Claude (troca automática, sem alterar código)
"""
import asyncio
import json
import logging
import os
import re

import websockets
from websockets.exceptions import ConnectionClosedOK, ConnectionClosedError

from personas import scripted_reply, SYSTEM_PROMPTS

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
log = logging.getLogger('openclaw')

PORT             = int(os.environ.get('PORT', 3001))
ANTHROPIC_API_KEY = os.environ.get('ANTHROPIC_API_KEY', '')
LLM_MODEL        = os.environ.get('LLM_MODEL', 'claude-haiku-4-5-20251001')
ALLOWED_ORIGINS  = [o.strip() for o in os.environ.get('ALLOWED_ORIGINS', '*').split(',')]


# ── CORS ─────────────────────────────────────────────────────────────────────

def _origin_allowed(origin) -> bool:
    if not origin or '*' in ALLOWED_ORIGINS:
        return True
    return any(origin.rstrip('/') == a.rstrip('/') for a in ALLOWED_ORIGINS)


# ── LLM ──────────────────────────────────────────────────────────────────────

async def llm_reply(npc: str, player_msg: str, npc_context: dict, history: list) -> str:
    try:
        import anthropic

        system = SYSTEM_PROMPTS.get(npc) or (
            f"Você é {npc}, um habitante do Miniverso. "
            "Responda em português brasileiro, de forma curta (1-3 frases), "
            "mantendo a personalidade do personagem. "
            f"Contexto atual: {json.dumps(npc_context, ensure_ascii=False)}."
        )

        messages = []
        for h in history[-8:]:          # últimas 4 trocas
            messages.append({'role': h['role'], 'content': h['content']})
        messages.append({'role': 'user', 'content': player_msg})

        client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        resp = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: client.messages.create(
                model=LLM_MODEL,
                max_tokens=300,
                system=system,
                messages=messages,
            )
        )
        return resp.content[0].text.strip()

    except Exception as e:
        log.warning(f'LLM erro ({e}) — usando scripted fallback')
        return scripted_reply(npc, player_msg)


# ── Handler ───────────────────────────────────────────────────────────────────

async def handler(websocket):
    origin = getattr(websocket, 'request_headers', {}).get('Origin', '') or \
             getattr(getattr(websocket, 'request', None), 'headers', {}).get('Origin', '')
    if not _origin_allowed(origin):
        log.warning(f'Origem bloqueada: {origin}')
        await websocket.close(1008, 'Origin not allowed')
        return

    addr = websocket.remote_address
    log.info(f'Conexão de {addr} (origin: {origin or "—"})')
    history: dict[str, list] = {}      # { npc_name: [{role, content}] }

    try:
        async for raw in websocket:
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                continue

            if data.get('event') != 'chat':
                continue

            msg_id      = data.get('id', 0)
            npc         = str(data.get('npc', '')).strip()
            player_msg  = str(data.get('player_msg', '')).strip()
            npc_context = data.get('npc_context') or {}

            if not player_msg or not npc:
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

    except (ConnectionClosedOK, ConnectionClosedError):
        pass
    except Exception as e:
        log.error(f'Erro no handler: {e}')
    finally:
        log.info(f'Desconectado: {addr}')


# ── Entry point ───────────────────────────────────────────────────────────────

async def main():
    mode = f'LLM ({LLM_MODEL})' if ANTHROPIC_API_KEY else 'scripted (sem API key)'
    log.info(f'OpenClaw v1.0 — porta {PORT} — modo: {mode}')
    log.info(f'ALLOWED_ORIGINS: {ALLOWED_ORIGINS}')

    async with websockets.serve(handler, '0.0.0.0', PORT):
        await asyncio.Future()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log.info('Servidor encerrado.')
