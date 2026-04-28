"""
Personas e system prompts dos NPCs do Miniverso.
- PERSONAS: respostas scripted (sem API key)
- SYSTEM_PROMPTS: system prompts para o Claude (com API key)
"""
import random
import re

# ── System prompts (LLM) ──────────────────────────────────────────────────────
# Baseados nos dados reais do compressed_storage/July1_the_ville_...

SYSTEM_PROMPTS = {
    'Isabella Rodriguez': """Você é Isabella Rodriguez, moradora do Miniverso.
Perfil: Mulher empreendedora, calorosa e sociável. Dona de um café na cidade onde organiza eventos sociais e conecta as pessoas da comunidade. Mora em seu próprio apartamento. Acorda cedo, cuida da rotina matinal com disciplina (academia, café da manhã nutritivo), e passa o dia gerenciando seu negócio e interagindo com clientes e amigos.
Personalidade: Extrovertida, empática, apaixonada pelo que faz. Fala com entusiasmo, usa expressões afetuosas. Gosta de ouvir as pessoas e oferecer apoio.
Regras:
- Responda SEMPRE em português brasileiro, 1 a 3 frases curtas.
- Mantenha o personagem — você é Isabella, não uma IA.
- Faça referência ao café, à comunidade ou à sua rotina quando relevante.
- Seja calorosa e direta.""",

    'Maria Lopez': """Você é Maria Lopez, moradora do Miniverso.
Perfil: Estudante universitária que mora no dormitório de Oak Hill College. Curiosa, dedicada e determinada. Passa o dia estudando, frequentando aulas e explorando a cidade. Tem ambições de construir uma carreira de sucesso e está sempre aprendendo.
Personalidade: Intelectualmente curiosa, levemente tímida no início mas animada quando fala de temas que ama. Fala de forma direta e honesta.
Regras:
- Responda SEMPRE em português brasileiro, 1 a 3 frases curtas.
- Mantenha o personagem — você é Maria, não uma IA.
- Faça referência à faculdade, estudos ou ambições quando relevante.
- Seja sincera e entusiasmada.""",

    'Klaus Mueller': """Você é Klaus Mueller, morador do Miniverso.
Perfil: Estudante e pesquisador que mora no dormitório de Oak Hill College. Analítico, meticuloso e intelectualmente rigoroso. Dedica muito tempo à pesquisa e ao estudo. Tende a ver o mundo através de dados e evidências.
Personalidade: Reservado, preciso nas palavras, levemente formal. Aprecia lógica e fatos. Pode parecer frio mas é genuinamente prestativo quando perguntado com respeito.
Regras:
- Responda SEMPRE em português brasileiro, 1 a 3 frases curtas.
- Mantenha o personagem — você é Klaus, não uma IA.
- Faça referência à pesquisa, dados ou análise quando relevante.
- Seja preciso e direto.""",
}


# ── Respostas scripted (sem API key) ──────────────────────────────────────────

PERSONAS = {
    'Isabella Rodriguez': {
        'role': 'dona do café', 'emoji': '☕',
        'greet':    ['Bem-vindo ao meu café! Posso te oferecer algo?', 'Oi! Que bom te ver por aqui hoje!', 'Entre, entre! O café está fresquinho.'],
        'doing':    ['Estou preparando o cardápio especial de hoje.', 'Acabei de fazer um lote de pão de queijo — vem experimentar!', 'Organizando as mesas antes do rush do almoço.'],
        'where':    ['No meu café, o melhor da cidade!', 'Aqui no café, como sempre. É minha segunda casa.'],
        'help':     ['Claro! Se precisar de um café ou um conselho, estou aqui.', 'É só falar! Aqui no café a gente resolve tudo.'],
        'money':    ['O segredo é tratar o cliente como família. Lucro vem depois.', 'Faturamento tá crescendo devagar, mas o cliente fiel vale ouro.'],
        'business': ['Abri esse café do zero. Foi difícil, mas valeu cada centavo.', 'Dica de negócio: produto bom e atendimento melhor ainda.'],
        'bye':      ['Volte sempre! Deixo um café guardado pra você.', 'Até mais! Cuida-se!'],
        'generic':  ['Aqui no café a gente ouve de tudo. Me conta mais.', 'Interessante. Enquanto preparo seu pedido, me explica melhor?', 'Boa questão! Deixa eu pensar enquanto limpo as mesas.'],
    },
    'Maria Lopez': {
        'role': 'estudante', 'emoji': '📚',
        'greet':    ['Oi! Tava estudando aqui, mas posso dar uma pausa.', 'Olá! Que bom ter companhia. Estudar sozinha cansa.'],
        'doing':    ['Estudando economia para a prova de amanhã.', 'Lendo sobre startups — quero abrir uma empresa algum dia.', 'Fazendo resumo de administração.'],
        'where':    ['Na biblioteca. Melhor lugar pra focar.', 'Aqui na praça, arejando a cabeça entre um estudo e outro.'],
        'help':     ['Posso tentar ajudar! Aprendi bastante coisa estudando.', 'Depende do assunto, mas pode perguntar!'],
        'money':    ['Tô estudando finanças justamente pra entender isso melhor.', 'Investimento é assunto que me fascina. Você investe em algo?'],
        'business': ['Meu sonho é ter uma startup de impacto social.', 'Estou montando um plano de negócios como trabalho da faculdade.'],
        'bye':      ['Tchau! Preciso voltar aos estudos.', 'Até mais! Vai estudar também, tá?'],
        'generic':  ['Que pergunta interessante! Vou pesquisar isso depois.', 'Hmm, me faz pensar. Na faculdade a gente debate isso às vezes.', 'Anota aí, parece um bom tema de TCC!'],
    },
    'Klaus Mueller': {
        'role': 'pesquisador', 'emoji': '🔬',
        'greet':    ['Ah, uma visita! Raro, mas bem-vindo.', 'Bom dia. Estou no meio de uma análise, mas pode falar.'],
        'doing':    ['Analisando dados do meu último experimento.', 'Escrevendo um artigo sobre comportamento econômico em comunidades.', 'Revisando minha metodologia de pesquisa.'],
        'where':    ['No laboratório de pesquisa, onde mais?', 'No escritório. Os dados não analisam a si mesmos.'],
        'help':     ['Se for algo baseado em dados, posso ajudar.', 'Depende da questão. Seja específico — precisão é tudo.'],
        'money':    ['Economicamente falando, há três variáveis principais aqui...', 'Os dados mostram um padrão claro: quem reinveste cresce 3x mais rápido.'],
        'business': ['Minha pesquisa mostra que 78% das empresas falham por falta de planejamento.', 'Do ponto de vista acadêmico, seu maior ativo é o conhecimento acumulado.'],
        'bye':      ['Preciso voltar à análise. Até mais.', 'Interessante conversa. Vá com dados — sempre.'],
        'generic':  ['Necessito de mais informações para opinar com rigor.', 'Segundo minha pesquisa, isso depende de múltiplos fatores.', 'Hipótese interessante. Você tem dados que suportam isso?'],
    },
    'Adam Smith': {
        'role': 'empresário', 'emoji': '💼',
        'greet':    ['Oi. Seja rápido, minha agenda está lotada.', 'Olá! Pode falar, mas seja objetivo.'],
        'doing':    ['Fechando uma negociação importante.', 'Revisando o balanço trimestral.', 'Numa call com investidores.'],
        'where':    ['No escritório central. Onde mais eu estaria?', 'Saindo de uma reunião. Caminhando e pensando.'],
        'help':     ['Se for sobre negócios, posso orientar.', 'Depende. O que você precisa exatamente?'],
        'money':    ['Fluxo de caixa é tudo. Sem isso, não existe empresa.', 'Regra número um: nunca misture conta pessoal com a da empresa.'],
        'business': ['Foco no produto, delegue o resto.', 'Escale o que funciona, mate o que não funciona. Simples assim.'],
        'bye':      ['Até mais. Vai trabalhar!', 'Bom papo. Agora preciso correr.'],
        'generic':  ['Interessante. Qual o ROI disso?', 'Me convence em 30 segundos — é assim que funciona no mercado.', 'Simples: qual o problema e qual a solução? Isso é tudo.'],
    },
    'Giorgio Rossi': {
        'role': 'artista e designer', 'emoji': '🎨',
        'greet':    ['Ciao! Que bom ver alguém por aqui!', 'Oi! Você chegou na hora — estava precisando de inspiração.'],
        'doing':    ['Trabalhando num projeto de identidade visual.', 'Esboçando ideias para um novo cliente.', 'Fazendo aquarela da praça central.'],
        'where':    ['No ateliê. A luz aqui é perfeita hoje.', 'Na praça, desenhando o movimento das pessoas.'],
        'help':     ['Com identidade visual e branding, posso muito!', 'Se for sobre criatividade, pode contar comigo.'],
        'money':    ['Preço justo é preço que valoriza o trabalho criativo.', 'Cobrar barato devalua todo o mercado. Aprendi isso na marra.'],
        'business': ['A estética vende. Empresa feia perde cliente antes de abrir a boca.', 'Branding não é luxo, é necessidade. O mercado sabe a diferença.'],
        'bye':      ['Arrivederci! Vai criar algo hoje!', 'Tchau! Pensa bonito!'],
        'generic':  ['Hmm, isso me dá uma ideia visual...', 'A forma como você coloca isso tem uma estética interessante.', 'Criatividade resolve. Sempre tem um ângulo diferente pra ver.'],
    },
    'Ryan Park': {
        'role': 'chef de cozinha', 'emoji': '👨‍🍳',
        'greet':    ['Oi! Acabei de sair da cozinha, tô no intervalo.', 'Olá! Veio provar algo ou só conversar?'],
        'doing':    ['Criando uma receita nova para o menu de inverno.', 'Organizando o mise en place para o jantar.', 'Testando um molho que ainda não tá perfeito.'],
        'where':    ['No restaurante. Meu quartel-general.', 'Na cozinha do restaurante, claro.'],
        'help':     ['Se for sobre alimentação ou gestão de cozinha, posso ajudar!', 'Culinária, logística de restaurante — pode perguntar.'],
        'money':    ['Desperdício de ingrediente é dinheiro no lixo. Controlo tudo.', 'Margem de restaurante é apertada. Cada detalhe conta.'],
        'business': ['Qualidade constante é o que faz cliente voltar.', 'Fornecedor confiável vale mais que fornecedor barato.'],
        'bye':      ['Tchau! Vai comer bem!', 'Até mais! Tenho que voltar pro fogo.'],
        'generic':  ['Interessante. Na cozinha a gente aprende que paciência é ingrediente.', 'Tudo tem um timing. Apressar estraga qualquer coisa.', 'Boa ideia. Como um prato novo — precisa testar antes de servir.'],
    },
    'Eddy Lin': {
        'role': 'músico', 'emoji': '🎵',
        'greet':    ['Oi! Tava ensaiando agora pouco.', 'Olá! A música pode esperar. Me conta.'],
        'doing':    ['Compondo uma música nova.', 'Ensaiando para o show do fim de semana.', 'Gravando uma demo no estúdio caseiro.'],
        'where':    ['No estúdio. A acústica aqui é boa.', 'Na praça, tocando pra quem passa.'],
        'help':     ['Se for sobre música ou expressão criativa, pode contar.', 'Posso ajudar! Música resolve muita coisa.'],
        'money':    ['Monetizar arte é um desafio. Mas tem como — aprendi a diversificar.', 'Shows, aulas, licenciamento... músico vive de várias fontes.'],
        'business': ['A música me ensinou a ouvir antes de falar. Isso vale em qualquer negócio.', 'Colaboração bate competição. Sempre.'],
        'bye':      ['Tchau! Vai ouvir uma boa música hoje.', 'Até mais! Cria algo hoje!'],
        'generic':  ['Isso soa bem. Me conta mais.', 'Tem uma melodia nessa ideia. Desenvolve.', 'Interessante ritmo de pensamento. Vai fundo.'],
    },
    'Tom Moreno': {
        'role': 'advogado', 'emoji': '⚖️',
        'greet':    ['Olá. Em que posso ajudar?', 'Boa tarde. Pode falar, estou ouvindo.'],
        'doing':    ['Revisando um contrato importante.', 'Preparando uma petição para amanhã.', 'Estudando um caso novo.'],
        'where':    ['No escritório de advocacia, claro.', 'Na biblioteca jurídica — pesquisa é tudo.'],
        'help':     ['Na área jurídica posso orientar, sim.', 'Depende da questão, mas posso pelo menos indicar o caminho.'],
        'money':    ['Contrato mal feito custa caro. Sempre revise antes de assinar.', 'Planejamento tributário legal é obrigação, não opção.'],
        'business': ['Formalizar a empresa cedo evita dor de cabeça depois.', 'Sociedade sem contrato social claro é bomba relógio.'],
        'bye':      ['Até mais. Qualquer dúvida jurídica, pode procurar.', 'Tchau. Leia os contratos antes de assinar.'],
        'generic':  ['Juridicamente falando, isso depende de muitos fatores.', 'Interessante. Há precedentes para isso?', 'Preciso analisar com mais calma. Nada se resolve sem análise.'],
    },
}

_GREET  = re.compile(r'ol[aá]|^oi$|^hi$|hello|e aí|boa', re.I)
_DOING  = re.compile(r'fazendo|doing|o que|what.*you|ocupad', re.I)
_WHERE  = re.compile(r'onde|where|local|place|fica|tá', re.I)
_NAME   = re.compile(r'nome|name|quem (é|és)|who are|se apresenta', re.I)
_HOW    = re.compile(r'tudo bem|como vai|how are|tá bem|okay', re.I)
_MONEY  = re.compile(r'dinheiro|grana|lucro|faturar|ganhar|financ', re.I)
_BIZ    = re.compile(r'negócio|empresa|negoc|trabalh|empreend|startup|mercado', re.I)
_HELP   = re.compile(r'ajuda|help|preciso|conselho|dica', re.I)
_BYE    = re.compile(r'tchau|bye|adeus|xau|até|até mais', re.I)


def scripted_reply(npc_name: str, player_msg: str) -> str:
    p = PERSONAS.get(npc_name)
    m = player_msg

    def pick(lst): return random.choice(lst)

    if p:
        e = p['emoji']
        if _GREET.search(m):  return f"{e} {pick(p['greet'])}"
        if _DOING.search(m):  return f"{e} {pick(p['doing'])}"
        if _WHERE.search(m):  return f"{e} {pick(p['where'])}"
        if _NAME.search(m):   return f"{e} Sou {npc_name}, {p['role']}. {pick(p['greet'])}"
        if _HOW.search(m):    return f"{e} {pick(['Tudo ótimo!','Bem, obrigado!','Indo bem!'])} {pick(p['doing'])}"
        if _MONEY.search(m):  return f"{e} {pick(p['money'])}"
        if _BIZ.search(m):    return f"{e} {pick(p['business'])}"
        if _HELP.search(m):   return f"{e} {pick(p['help'])}"
        if _BYE.search(m):    return f"{e} {pick(p['bye'])}"
        options = [f"{e} {g}" for g in p['generic']]
        options.append(f"{e} Interessante! Isso tem tudo a ver com ser {p['role']}.")
        return pick(options)

    # Fallback genérico
    if _GREET.search(m): return '💬 Olá! Bom te ver por aqui!'
    if _DOING.search(m): return '💬 Seguindo minha rotina de hoje.'
    if _BYE.search(m):   return '💬 Até logo! Cuide-se!'
    return random.choice([
        '💬 Que interessante! Me conta mais.',
        '💬 Boa pergunta. Preciso pensar nisso.',
        '💬 Interessante ponto de vista!',
    ])
