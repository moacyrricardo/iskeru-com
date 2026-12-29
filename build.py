#!/usr/bin/env python3
"""Zero-dependency static-site generator for iskeru.com.

Edit the CONTENT/PRODUCTS data below once; running this script regenerates
both languages (English at /, Portuguese at /pt/) as plain static HTML.

    python3 build.py

No external dependencies — standard library only.
"""

import hashlib
import html
import json
import os
import re
import shutil
import sys
import urllib.error
import urllib.request

SITE = "https://iskeru.com"
EMAIL = "contato@iskeru.com"
# GA4 web-stream Measurement ID for the iskeru.com property. This is a public,
# client-side value (it appears in every page's source by design), so committing
# it is correct — no secret handling. Leave empty ("") to emit no analytics
# markup at all (clean build with no tag, no banner).
GA_MEASUREMENT_ID = "G-H4S91E1LWD"
LINKEDIN = "https://www.linkedin.com/in/moacyrricardo"
GITHUB = "https://github.com/moacyrricardo"
OG_IMAGE = "/assets/og-image.png"  # 1200x630 social card (asset produced separately)


def _asset_version(rel):
    """Short content hash for cache-busting: /assets/* is cached for days by the
    browser and Cloudflare, so a changed file must get a new URL to be picked up."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), rel), "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:10]


STYLES_HREF = "/assets/styles.css?v=" + _asset_version("assets/styles.css")
NBHY = "&#8209;"  # non-breaking hyphen, for "lineu-ai"
PERSON_NAME = "Moacyr Ricardo"
# Full legal name and the short form used in older third-party sources (book, talks).
# Stated on /about/ and as Person.alternateName so readers and crawlers can tell the
# names refer to one person.
PERSON_FULL_NAME = "Moacyr Ricardo Pereira Neto"
PERSON_ALT_NAMES = [PERSON_FULL_NAME, "Moacyr Pereira Neto", "Moacyr Pereira"]

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
# Static source assets copied verbatim into dist/ (web root) alongside generated
# HTML. The whole assets/ directory is copied, so the 1200x630 social card at
# assets/og-image.png (referenced by og:image / twitter:image) ships automatically
# once the design asset is dropped in — see OG_IMAGE.
STATIC = ["assets", "favicon.svg", "robots.txt"]

LANGS = ["en", "pt"]
HTML_LANG = {"en": "en", "pt": "pt-BR"}
OG_LOCALE = {"en": "en_US", "pt": "pt_BR"}
LANG_LABEL = {"en": "EN", "pt": "PT"}

# page key -> URL path per language
ROUTES = {
    "home":     {"en": "/",          "pt": "/pt/"},
    "products": {"en": "/products/", "pt": "/pt/produtos/"},
    "about":    {"en": "/about/",    "pt": "/pt/sobre/"},
    # Intent-matched service pages (spec 002): each ranks for one commercial query.
    "fractional_cto": {"en": "/fractional-cto/",    "pt": "/pt/cto-fracional/"},
    "custom_dev":     {"en": "/custom-development/", "pt": "/pt/desenvolvimento/"},
    # Minimal privacy / cookie policy backing the consent banner (spec 004).
    "privacy":        {"en": "/privacy/",           "pt": "/pt/privacidade/"},
    # The 404 is a single bilingual file served at the web root via nginx
    # error_page. There is no /pt/ variant, so both languages point at the same
    # absolute path — it is reachable at any depth, never via nav or sitemap.
    "notfound": {"en": "/404.html",  "pt": "/404.html"},
}

NAV = {
    "en": {"products": "Products", "company": "Company",
           "consulting": "Profile", "contact": "Contact",
           "fractional_cto": "Fractional CTO", "custom_dev": "Custom development",
           "privacy": "Privacy", "posts": "Posts"},
    "pt": {"products": "Produtos", "company": "Empresa",
           "consulting": "Perfil", "contact": "Contato",
           "fractional_cto": "CTO Fracional", "custom_dev": "Desenvolvimento",
           "privacy": "Privacidade", "posts": "Posts"},
}

BADGE = {"live": {"en": "Live", "pt": "No ar"},
         "soon": {"en": "Coming soon", "pt": "Em breve"},
         "oss":  {"en": "Open source", "pt": "Código aberto"}}

CATEGORIES = ["finance", "automation", "meetings", "infra", "construction", "events", "buildings"]
CAT_NAME = {
    "finance":      {"en": "Finance", "pt": "Finanças"},
    "automation":   {"en": "Automation", "pt": "Automação"},
    "meetings":     {"en": "Meetings", "pt": "Reuniões"},
    "infra":        {"en": "Infrastructure", "pt": "Infraestrutura"},
    "construction": {"en": "Construction & renovation", "pt": "Obras & reformas"},
    "events":       {"en": "Events", "pt": "Eventos"},
    "buildings":    {"en": "Buildings & condos", "pt": "Condomínios"},
}
CAT_TAG = {
    "finance":      {"en": "Organize, automate and understand your money",
                     "pt": "Organização, automação e finanças pessoais"},
    "automation":   {"en": "Self-healing automation, driven by AI",
                     "pt": "Automação autorregenerativa, movida a IA"},
    "meetings":     {"en": "Local AI for what happens in your calls",
                     "pt": "IA local para o que acontece nas suas calls"},
    "infra":        {"en": "Agent-operable tooling for your machines",
                     "pt": "Ferramentas para suas máquinas, operáveis por agentes de IA"},
    "construction": {"en": "Track your renovation, end to end",
                     "pt": "Acompanhe sua obra, do começo ao fim"},
    "events":       {"en": "Invitations & confirmation of attendance",
                     "pt": "Convites & confirmação de presença"},
    "buildings":    {"en": "Building management over WhatsApp",
                     "pt": "Gestão predial pelo WhatsApp"},
}

PRODUCTS = [
    {
        "slug": "boletim", "cat": "finance", "status": "live",
        "name": "boletim", "icon": "file-text", "link": "https://boletim.iskeru.com",
        "en": {
            "tag": "Financial automation & organization",
            "short": "Reads and organizes statements, boletos and receipts — built for Brazilian banks.",
            "desc": "iskeru's financial automation engine. It reads and organizes bank and credit-card statements, boletos, notifications and receipts — with parsing aware of Brazilian bank layouts (Itaú, Bradesco, Nubank, Inter and others), recognizing TED/DOC origins, Pix keys and tax codes. It also helps split bills and connects the services you already use.",
            "features": ["Bank and credit-card statements", "Boletos, notifications and receipts",
                         "Bill splitting and allocation rules", "Integrations (ContaAzul, Splitwise, Google and more)"],
            "cta": "Visit boletim.iskeru.com",
        },
        "pt": {
            "tag": "Automação &amp; organização financeira",
            "short": "Lê e organiza extratos, boletos e recibos — feito para os bancos brasileiros.",
            "desc": "O motor de automação financeira da iskeru. Lê e organiza extratos bancários e de cartão, boletos, notificações e recibos — com parsing ciente dos layouts dos bancos brasileiros (Itaú, Bradesco, Nubank, Inter e outros), reconhecendo origens TED/DOC, chaves Pix e códigos fiscais. Também ajuda a dividir contas e conecta os serviços que você já usa.",
            "features": ["Extratos bancários e de cartão", "Boletos, notificações e recibos",
                         "Divisão de contas e regras de rateio", "Integrações (ContaAzul, Splitwise, Google e mais)"],
            "cta": "Acessar boletim.iskeru.com",
        },
    },
    {
        "slug": "minhabufunfa", "cat": "finance", "status": "live",
        "name": "minhabufunfa", "icon": "wallet", "link": "https://minhabufunfa.iskeru.com",
        "en": {
            "tag": "Personal finance",
            "short": "Track transactions, accounts and budgets for everyday personal finance.",
            "desc": "Personal finance for everyday life. Record transactions, track accounts, budgets and payments, and get a clear view of where your money goes — simple and direct.",
            "features": ["Income and expense entries", "Accounts and budgets",
                         "Payment tracking", "A consolidated view of your finances"],
            "cta": "Visit minhabufunfa.iskeru.com",
        },
        "pt": {
            "tag": "Finanças pessoais",
            "short": "Acompanhe lançamentos, contas e orçamentos no dia a dia.",
            "desc": "Controle de finanças pessoais para o dia a dia. Registre lançamentos, acompanhe contas, orçamentos e pagamentos e tenha uma visão clara de para onde vai o seu dinheiro — simples e direto.",
            "features": ["Lançamentos de receitas e despesas", "Contas e orçamentos",
                         "Acompanhamento de pagamentos", "Visão consolidada das finanças"],
            "cta": "Acessar minhabufunfa.iskeru.com",
        },
    },
    {
        "slug": "lineu-ai", "cat": "finance", "status": "soon", "ai": True,
        "name": "lineu" + NBHY + "ai", "icon": "sparkles",
        "en": {
            "tag": "AI financial automation",
            "short": "Turns messy statements into organized spreadsheet data — no manual entry.",
            "desc": "The bridge between messy bank data and professional financial analysis. lineu" + NBHY + "ai turns statements (PDF, CSV, OFX) and email attachments into organized, categorized data delivered straight to Google Sheets or your cloud storage — no manual data entry. Aimed at financial consultants and spreadsheet power-users, it makes boletim's automation available as a self-serve SaaS.",
            "features": ["Statements in PDF, CSV and OFX become structured data", "Automatic categorization",
                         "Delivered straight to Google Sheets / cloud", "Gmail integration to capture attachments"],
            "note": "In development — coming soon at lineu" + NBHY + "ai.iskeru.com.",
        },
        "pt": {
            "tag": "Automação financeira com IA",
            "short": "Transforma extratos bagunçados em dados organizados na planilha — sem digitação.",
            "desc": "A ponte entre extratos bancários bagunçados e a análise financeira profissional. O lineu" + NBHY + "ai transforma extratos (PDF, CSV, OFX) e anexos de e-mail em dados organizados e categorizados, entregues direto no Google Sheets ou no seu armazenamento na nuvem — sem digitação manual. Voltado a consultores financeiros e quem vive de planilhas, é o produto que torna a automação do boletim acessível como um SaaS self-service.",
            "features": ["Extratos em PDF, CSV e OFX viram dados estruturados", "Categorização automática",
                         "Entrega direta no Google Sheets / nuvem", "Integração com Gmail para captura de anexos"],
            "note": "Em desenvolvimento — em breve em lineu" + NBHY + "ai.iskeru.com.",
        },
    },
    {
        "slug": "cevem", "cat": "events", "status": "live",
        "name": "Cevem.Ai", "icon": "calendar", "link": "https://cevem.ai",
        "en": {
            "tag": "Invitations & RSVP",
            "short": "AI-designed party invites, RSVPs with headcounts and live check-in at the door.",
            "desc": "Upload your art or let AI design the invite, share it on WhatsApp and collect RSVPs with adults and children already counted — so you order food, cake and favors in the right amount. Live check-in at the door, gift and size suggestions with no ads. Start free; unlock a party with a single Pix payment, no subscription.",
            "features": ["Invite designed by AI", "RSVP with adults and children counted",
                         "Live check-in at the door", "Free to start, one-time Pix payment"],
            "cta": "Visit cevem.ai",
        },
        "pt": {
            "tag": "Convites &amp; confirmação de presença",
            "short": "Convite feito por IA, confirmações com adultos e crianças contados e check-in na portaria.",
            "desc": "Suba a sua arte ou deixe a IA desenhar o convite, compartilhe no WhatsApp e receba as confirmações de presença (RSVP) com adultos e crianças já contados — e encomende comida, bolo e lembrancinhas na medida certa. Check-in ao vivo na portaria, sugestões de tamanhos e presentes sem anúncios. Comece grátis; desbloqueie a festa com um único Pix, sem mensalidade.",
            "features": ["Convite desenhado por IA", "Confirmações com adultos e crianças contados",
                         "Check-in ao vivo na portaria", "Comece grátis, pagamento único via Pix"],
            "cta": "Acessar cevem.ai",
        },
    },
    {
        "slug": "pacdoorman", "cat": "buildings", "status": "soon", "ai": True,
        "name": "pacdoorman", "icon": "package",
        "cta_href": "mailto:" + EMAIL + "?subject=pacdoorman",
        "en": {
            "tag": "Package management over WhatsApp",
            "short": "Building package management entirely over WhatsApp, powered by AI.",
            "desc": "Package management for residential buildings entirely over WhatsApp, powered by AI. The doorman photographs the package label, the AI reads it and identifies the apartment, and the resident is notified automatically — pickup is confirmed with a 6-digit code. Building managers register residents by message or bulk import. Doorman, manager and resident interact only through WhatsApp, with no app to install.",
            "features": ["Package registration by photo, read by AI", "Automatic resident notification",
                         "Pickup by 6-digit code or by name", "Resident registration by message or CSV",
                         "All over WhatsApp — no app to install"],
            "note": "In development — coming soon.",
            "cta": "I'm interested",
        },
        "pt": {
            "tag": "Gestão de encomendas pelo WhatsApp",
            "short": "Gestão de encomendas do prédio inteiramente pelo WhatsApp, com IA.",
            "desc": "Gestão de encomendas para prédios residenciais inteiramente pelo WhatsApp, com inteligência artificial. O porteiro fotografa a etiqueta da encomenda, a IA lê os dados e identifica o apartamento, e o morador é avisado automaticamente — a retirada é confirmada por um código de 6 dígitos. Síndicos cadastram moradores por mensagem ou importação em massa. Porteiro, síndico e morador interagem só pelo WhatsApp, sem app para instalar.",
            "features": ["Registro de encomendas por foto, com leitura por IA", "Notificação automática ao morador",
                         "Retirada por código de 6 dígitos ou por nome", "Cadastro de moradores por mensagem ou CSV",
                         "Tudo pelo WhatsApp — sem app para instalar"],
            "note": "Em desenvolvimento — novidades em breve.",
            "cta": "Tenho interesse",
        },
    },
    {
        "slug": "hive", "cat": "automation", "status": "soon", "ai": True,
        "name": "hive", "icon": "cpu",
        "cta_href": "mailto:" + EMAIL + "?subject=hive",
        "en": {
            "tag": "AI browser & desktop automation",
            "short": "Automate any browser or desktop workflow in plain language — undetectable and self-healing.",
            "desc": "A self-healing RPA platform that automates browser and desktop workflows from natural language. Hive drives a real browser on real hardware, so the automation can't be fingerprinted as a bot, and an LLM with vision reads each screen to decide the next step — so your automations survive UI redesigns and repair themselves. A central “Queen” orchestrates lightweight workers running on Raspberry Pis or any desktop.",
            "features": ["Describe the task in plain language", "Real browser on real hardware — no bot detection",
                         "LLM vision adapts to UI changes automatically", "Reusable workflow templates"],
            "note": "In development — coming soon.",
            "cta": "I'm interested",
        },
        "pt": {
            "tag": "Automação de navegador &amp; desktop com IA",
            "short": "Automatize qualquer fluxo de navegador ou desktop em linguagem natural — indetectável e autorregenerativo.",
            "desc": "Uma plataforma de RPA autorregenerativa que automatiza fluxos de navegador e desktop a partir de linguagem natural. O Hive controla um navegador real em hardware real, então a automação não é identificada como robô, e uma IA com visão lê cada tela para decidir o próximo passo — assim suas automações sobrevivem a mudanças de interface e se consertam sozinhas. Uma “Rainha” central orquestra workers leves rodando em Raspberry Pis ou qualquer desktop.",
            "features": ["Descreva a tarefa em linguagem natural", "Navegador real em hardware real — sem detecção de robô",
                         "Visão por IA se adapta a mudanças de interface", "Templates de fluxo reutilizáveis"],
            "note": "Em desenvolvimento — em breve.",
            "cta": "Tenho interesse",
        },
    },
    {
        "slug": "obralog", "cat": "construction", "status": "soon", "ai": True,
        "name": "obralog", "icon": "layers",
        "cta_href": "mailto:" + EMAIL + "?subject=obralog",
        "en": {
            "tag": "AI renovation & works tracking",
            "short": "Track your renovation end to end — contractor reports parsed by AI, every fact traceable to its source.",
            "desc": "A renovation tracking platform for homeowners. Upload contractor progress reports and obralog extracts tasks and events page by page with AI, keeping the source quote behind every item so you can trace it back. See the project by timeline, room, service type or contractor; keep receipts, invoices and conversation exports structured and searchable; and log on-site inspections with photos straight from your phone.",
            "features": ["Contractor PDF reports parsed by AI", "Timeline, room, service and contractor views",
                         "Receipts & invoices structured and searchable", "Mobile on-site inspections with photos",
                         "Full provenance — trace every fact to its source"],
            "note": "In development — coming soon.",
            "cta": "I'm interested",
        },
        "pt": {
            "tag": "Acompanhamento de obras &amp; reformas com IA",
            "short": "Acompanhe sua reforma do início ao fim — relatórios da obra lidos por IA, com cada dado rastreável à fonte.",
            "desc": "Uma plataforma de acompanhamento de reformas para quem constrói ou reforma. Envie os relatórios de andamento do empreiteiro e o obralog extrai tarefas e eventos página por página com IA, guardando a citação de origem de cada item para você rastrear depois. Veja a obra por linha do tempo, cômodo, tipo de serviço ou prestador; mantenha recibos, notas fiscais e conversas estruturados e pesquisáveis; e registre vistorias no local com fotos direto do celular.",
            "features": ["Relatórios em PDF do empreiteiro lidos por IA", "Visões por linha do tempo, cômodo, serviço e prestador",
                         "Recibos e notas fiscais estruturados e pesquisáveis", "Vistorias no local com fotos pelo celular",
                         "Rastreabilidade total — cada dado ligado à sua fonte"],
            "note": "Em desenvolvimento — em breve.",
            "cta": "Tenho interesse",
        },
    },
    {
        "slug": "compute-admin", "cat": "infra", "status": "oss", "ai": True,
        "name": "compute" + NBHY + "admin", "icon": "cpu", "oss": True,
        "cta_href": "https://github.com/moacyrricardo/compute-admin", "cta_icon": "github",
        "en": {
            "tag": "Agent-operable fleet management over MCP",
            "short": "Let an AI agent monitor and run ops on your SSH machines — every action gated by a human approval.",
            "desc": "An open-source MCP server (with a thin web UI) for managing a fleet of SSH-reachable machines through pre-approved recipes. An AI agent — or you — can register machines, auto-discover the apps and services running on them, monitor host and per-app health, and run approved operations (reload nginx, restart a container, run a deploy script) with output streamed live. The catch that makes it safe to hand to an agent: execution is gated by a UI-only human approval — anything can be registered over MCP, but only a person clicking approve turns an action into something MCP can run.",
            "features": ["Register & auto-discover SSH machines, recipes and apps", "Human-approved actions — the safety gate",
                         "Fleet monitoring: host vitals + per-app health, ops inline", "Live-streamed output with a full audit trail",
                         "Open source — connect any MCP agent"],
            "note": "Open source and working — self-host it and connect your MCP agent.",
            "cta": "View on GitHub",
        },
        "pt": {
            "tag": "Gestão de frota operável por agentes, via MCP",
            "short": "Deixe um agente de IA monitorar e executar operações em máquinas SSH — cada ação com aprovação humana.",
            "desc": "Um servidor MCP de código aberto (com uma UI web enxuta) para gerenciar uma frota de máquinas acessíveis por SSH através de receitas pré-aprovadas. Um agente de IA — ou você — pode cadastrar máquinas, descobrir automaticamente os apps e serviços que rodam nelas, monitorar a saúde do host e de cada app, e executar operações aprovadas (recarregar o nginx, reiniciar um contêiner, rodar um script de deploy) com a saída transmitida ao vivo. O detalhe que torna seguro entregar a um agente: a execução é liberada por uma aprovação humana feita só na UI — qualquer coisa pode ser registrada via MCP, mas só uma pessoa clicando em aprovar transforma uma ação em algo que o MCP pode executar.",
            "features": ["Cadastro e descoberta automática de máquinas, receitas e apps", "Ações aprovadas por humanos — o portão de segurança",
                         "Monitoramento da frota: vitais do host + saúde por app, ops inline", "Saída ao vivo com trilha de auditoria completa",
                         "Código aberto — conecte qualquer agente MCP"],
            "note": "Código aberto e funcionando — rode você mesmo e conecte seu agente MCP.",
            "cta": "Ver no GitHub",
        },
    },
    {
        "slug": "moacyr-skills", "cat": "infra", "status": "oss", "ai": True,
        "name": "moacyr" + NBHY + "skills", "icon": "package", "oss": True,
        "cta_href": "https://moacyrricardo.github.io/skills", "cta_icon": "arrow-right",
        "en": {
            "tag": "A personal Claude Code plugin marketplace",
            "short": "The plugins I use every day to carry work from a rough idea to an open PR — installable in one command.",
            "desc": "An open-source marketplace of Claude Code plugins — the custom skills, agents and commands I use on my own projects, day to day. The core is spec-workflow: a numbered specs/ catalog where every decision lives as a file that moves todo → doing → done, with commands that carry it from a rough idea through implementation and evaluation to an open PR, plus an autopilot agent that drains the backlog unattended. Around it sit the pieces that make that loop trustworthy: live-verify drives a real browser to prove a feature works against the running app, rich-html turns scattered sources into self-contained interactive reports and decision surfaces, and prototype builds clickable mocks in the product's own look. Register the marketplace once and each plugin is a single command away.",
            "features": ["spec-workflow — a specs/ catalog from idea to open PR", "autopilot — an agent that drains the backlog unattended",
                         "live-verify — browser-driven proof a feature really works", "rich-html — interactive reports and decision surfaces",
                         "prototype — clickable mocks in the product's own look"],
            "note": "Open source (MIT) — add the marketplace and install what you need.",
            "cta": "Explore the plugins",
        },
        "pt": {
            "tag": "Um marketplace pessoal de plugins do Claude Code",
            "short": "Os plugins que uso todo dia para levar um trabalho de uma ideia solta até um PR aberto — instaláveis com um comando.",
            "desc": "Um marketplace de código aberto de plugins do Claude Code — as skills, agentes e comandos que uso nos meus próprios projetos, no dia a dia. O núcleo é o spec-workflow: um catálogo numerado em specs/ onde cada decisão vive como um arquivo que caminha de todo → doing → done, com comandos que a conduzem da ideia solta à implementação, à avaliação e a um PR aberto, além de um agente autopilot que esvazia a fila sem supervisão. Em volta dele ficam as peças que tornam esse ciclo confiável: o live-verify dirige um navegador real para provar que um recurso funciona no app rodando, o rich-html transforma fontes espalhadas em relatórios interativos autocontidos e superfícies de decisão, e o prototype cria mocks clicáveis com a cara do próprio produto. Registre o marketplace uma vez e cada plugin fica a um comando de distância.",
            "features": ["spec-workflow — um catálogo specs/ da ideia ao PR aberto", "autopilot — um agente que esvazia a fila sem supervisão",
                         "live-verify — prova por navegador de que o recurso funciona", "rich-html — relatórios interativos e superfícies de decisão",
                         "prototype — mocks clicáveis com a cara do produto"],
            "note": "Código aberto (MIT) — adicione o marketplace e instale o que precisar.",
            "cta": "Conhecer os plugins",
        },
    },
    {
        "slug": "fofoca", "cat": "meetings", "status": "oss", "ai": True,
        "name": "fo" + NBHY + "foca", "icon": "mic", "oss": True,
        "cta_href": "https://moacyrricardo.github.io/fofoca/", "cta_icon": "download",
        "cta2_href": "https://github.com/moacyrricardo/fofoca", "cta2_icon": "github",
        "en": {
            "tag": "Local meeting notes, pt-BR first",
            "short": "Records and transcribes your calls live and writes checked notes — 100% on your machine.",
            "desc": "An open-source meeting-notes app that runs entirely on your machine. It records the microphone and the call audio on separate tracks, transcribes live with Whisper and keeps a running summary during the call; afterwards it separates who spoke and writes notes where each point cites the part of the transcript it came from, with the numbers checked against it. No bot joins the call, nothing goes to the cloud, no account. Built for an ordinary laptop: it runs on a 2 GB GPU by swapping the speech and language models.",
            "features": ["Live pt-BR transcription (Whisper large-v3-turbo)", "Summary and tasks checked against the transcript",
                         "Speaker separation after the call", "Calendar via iCal, replay with word-by-word transcript",
                         "Tasks across meetings, filtered by label", "Any Vulkan GPU (2 GB is enough) or CPU only",
                         "Open source (MIT)"],
            "note": "Pre-alpha — Linux x86-64 test builds (AppImage, .deb).",
            "cta": "Download &amp; install",
            "cta2": "View on GitHub",
        },
        "pt": {
            "tag": "Notas de reunião locais, pt-BR first",
            "short": "Grava e transcreve suas calls ao vivo e gera notas checadas — 100% na sua máquina.",
            "desc": "Um app open source de notas de reunião que roda inteiro na sua máquina. Grava o microfone e o áudio da call em trilhas separadas, transcreve ao vivo com Whisper e mantém um resumo parcial durante a call; depois, separa quem falou e gera notas em que cada ponto cita o trecho da transcrição de onde saiu, com os números conferidos contra ela. Nenhum bot entra na call, nada vai pra nuvem, sem conta. Feito pra notebook comum: roda numa GPU de 2 GB alternando os modelos de fala e de linguagem.",
            "features": ["Transcrição ao vivo em pt-BR (Whisper large-v3-turbo)", "Resumo e tarefas checados contra a transcrição",
                         "Separação de falantes depois da call", "Calendário via iCal, replay com transcrição palavra por palavra",
                         "Tarefas de todas as reuniões, filtradas por rótulo", "Qualquer GPU com Vulkan (2 GB bastam) ou só CPU",
                         "Código aberto (MIT)"],
            "note": "Pré-alpha — builds de teste para Linux x86-64 (AppImage, .deb).",
            "cta": "Baixar e instalar",
            "cta2": "Ver no GitHub",
        },
    },
]

# Development capabilities (the "what I work with" grid on the profile)
CAPABILITIES = [
    {"icon": "cpu",
     "en": ("AI services", "LLM-powered features, extraction and automation."),
     "pt": ("Serviços de IA", "Recursos, extração e automação com LLMs.")},
    {"icon": "plug",
     "en": ("Integrations", "Connecting banks, gateways and third-party APIs."),
     "pt": ("Integrações", "Conexão com bancos, gateways e APIs de terceiros.")},
    {"icon": "filter",
     "en": ("Extraction pipelines", "Turning PDFs, statements and documents into structured data."),
     "pt": ("Pipelines de extração", "Transformando PDFs, extratos e documentos em dados estruturados.")},
    {"icon": "credit-card",
     "en": ("Payment providers", "Pix, boletos and checkout flows (AbacatePay, Mercado Pago)."),
     "pt": ("Meios de pagamento", "Pix, boletos e fluxos de checkout (AbacatePay, Mercado Pago).")},
    {"icon": "shield",
     "en": ("Security & auth", "Authentication, secrets handling and audit trails."),
     "pt": ("Segurança & autenticação", "Autenticação, gestão de segredos e trilhas de auditoria.")},
    {"icon": "layers",
     "en": ("Architecture", "Backends that survive growth — I helped one go from a few listings a month to thousands of visits a week."),
     "pt": ("Arquitetura", "Backends que aguentam crescer — ajudei um a sair de poucos anúncios por mês pra milhares de visitas por semana.")},
]

# Experience timeline
# Leadership & team-building proof — the people axis (separate from tech capabilities)
STATS = [
    {"num": "200+", "en": "engineers hired", "pt": "engenheiros contratados"},
    {"num": "400+", "en": "interviewed", "pt": "entrevistados"},
    {"num": "15+", "en": "teams supported", "pt": "times apoiados"},
]

LEADERSHIP = [
    {"icon": "user-plus",
     "en": "Helped build and scale engineering hiring at QuintoAndar.",
     "pt": "Ajudei a construir e escalar a contratação de engenharia na QuintoAndar."},
    {"icon": "trending-up",
     "en": "Hired interns and new grads who grew into directors.",
     "pt": "Contratei estagiários e recém-formados que cresceram até diretores."},
    {"icon": "trending-up",
     "en": "Mentored junior engineers who are now senior and principal.",
     "pt": "Mentorei engenheiros juniores que hoje são seniores e principais."},
    {"icon": "users",
     "en": "Coached experienced engineers into engineering leaders.",
     "pt": "Fiz coaching de engenheiros experientes que viraram líderes de engenharia."},
]

TIMELINE = [
    {"org": {"en": "Advisory & Fractional CTO", "pt": "Advisory e CTO fracional"},
     "period": {"en": "2024 – now", "pt": "2024 – hoje"},
     "en": ("Independent tech advisor",
            "Fractional CTO and advisory for companies and startups: architecture, hiring and technical direction."),
     "pt": ("Tech advisor independente",
            "CTO fracional e advisory pra empresas e startups: arquitetura, contratação e direção técnica.")},
    {"org": "QuintoAndar", "period": {"en": "2013 – 2025", "pt": "2013 – 2025"},
     "en": ("One of the first engineers",
            "From the product's foundation to leading engineering across 15+ teams and 200+ services."),
     "pt": ("Um dos primeiros engenheiros",
            "Da base do produto à liderança de engenharia em 15+ times e 200+ serviços."),
     # Role progression, newest first (titles as on LinkedIn).
     "steps": [("2022 – 2025", "Principal Software Engineer"),
               ("2021 – 2022", "Director of Software Engineering"),
               ("2019 – 2021", "Head of Software Engineering"),
               ("2017 – 2019", "Engineering Manager"),
               ("2014 – 2017", "Lead Engineer"),
               ("2013 – 2014", "Software Engineer")]},
    {"org": {"en": "Before QuintoAndar", "pt": "Antes do QuintoAndar"},
     "period": {"en": "2006 – 2012", "pt": "2006 – 2012"},
     "en": ("CFlex · Veridis · AsGa · Dextra",
            "At CFlex I went deep into quality processes and speed — Java, Grails and TDD. Veridis gave me the full cycle: developing, shipping, deploying, customer support and thinking about the product, on biometric and RFID access control with embedded software on turnstiles. At AsGa, Java desktop applications. And Dextra, the internship that bridged the gap between what I learned in class and the tools the market used — Ruby on Rails, Java, Struts, Spring. These were the years of gathering experience, so I could join QuintoAndar with something to add."),
     "pt": ("CFlex · Veridis · AsGa · Dextra",
            "Na CFlex mergulhei em processos de qualidade e em velocidade — Java, Grails e TDD. A Veridis me deu o ciclo completo: desenvolver, entregar, fazer deploy, atender cliente e pensar o produto, num sistema de controle de acesso com biometria e RFID e software embarcado nas catracas. Na AsGa, aplicações Java desktop. E a Dextra, o estágio que preencheu a distância entre o que eu aprendia na faculdade e as ferramentas que o mercado usava — Ruby on Rails, Java, Struts, Spring. Foram os anos de juntar experiência pra chegar no QuintoAndar com algo a somar.")},
    {"org": {"en": "Education", "pt": "Formação"},
     "period": {"en": "2004 – 2012", "pt": "2004 – 2012"},
     "en": ("Unicamp · COTUCA",
            "BSc in Computer Science at Unicamp (2008–2012); IT technician at COTUCA, Unicamp's technical school (2004–2006)."),
     "pt": ("Unicamp · COTUCA",
            "Ciência da Computação na Unicamp (2008–2012); técnico em informática no COTUCA, o colégio técnico da Unicamp (2004–2006).")},
]

# Selected public GitHub projects (curated; ordered by most recently updated)
GITHUB_PROJECTS = [
    {"name": "skills", "icon": "package", "lang": "Claude Code",
     "url": "https://github.com/moacyrricardo/skills",
     "en": "My personal Claude Code plugin marketplace — spec-driven development, live verification, interactive reports and clickable mocks.",
     "pt": "Meu marketplace pessoal de plugins do Claude Code — desenvolvimento guiado por specs, verificação ao vivo, relatórios interativos e mocks clicáveis."},
    {"name": "compute-admin", "icon": "cpu", "lang": "Java",
     "url": "https://github.com/moacyrricardo/compute-admin",
     "en": "Lightweight fleet management over MCP — let an AI agent monitor and run ops on your SSH machines, safely gated by human approval.",
     "pt": "Gestão leve de frota via MCP — deixe um agente de IA monitorar e executar operações em máquinas SSH, com aprovação humana."},
    {"name": "docusign-cli", "icon": "file-text", "lang": "Java",
     "url": "https://github.com/moacyrricardo/docusign-cli",
     "en": "Command-line client for DocuSign, in Java.",
     "pt": "Cliente de linha de comando para o DocuSign, em Java."},
    {"name": "java-pix", "icon": "credit-card", "lang": "Java",
     "url": "https://github.com/moacyrricardo/java-pix",
     "en": "Java library to build Brazil's PIX copia-e-cola and static QR codes.",
     "pt": "Biblioteca Java para gerar PIX copia-e-cola e QR Code estático."},
    {"name": "splitwise-jax-rs", "icon": "plug", "lang": "Java",
     "url": "https://github.com/moacyrricardo/splitwise-jax-rs",
     "en": "JAX-RS interfaces for the Splitwise API.",
     "pt": "Interfaces JAX-RS para a API do Splitwise."},
    {"name": "maven-slack", "icon": "code", "lang": "Java",
     "url": "https://github.com/moacyrricardo/maven-slack",
     "en": "Maven plugin for Slack integration.",
     "pt": "Plugin Maven para integração com o Slack."},
]

# Per-page copy (everything that isn't product data)
T = {
    "en": {
        "footer_note": "Digital products that simplify everyday life.",
        "skip": "Skip to content",
        # cookie-consent banner (spec 004)
        "consent_title": "We value your privacy",
        "consent_body": "We use analytics cookies to understand how the site is used and improve it. They're only set if you accept.",
        "consent_accept": "Accept",
        "consent_decline": "Decline",
        "consent_privacy": "Privacy policy",
        # home
        "home_title": "iskeru — digital products that simplify everyday life",
        "home_desc": "iskeru builds focused digital products across finance, AI automation, construction and events — boletim, hive, obralog, Cevem.Ai and more.",
        "hero_h1": "Small products for the annoying parts of everyday life.",
        "hero_lede": "From bank statements to party invites. iskeru is where I build my own products — each does one thing, lives at its own address and moves at its own pace.",
        "btn_products": "See products",
        "btn_about": "About iskeru",
        "products_title": "The products",
        "products_sub": "Each at its own address.",
        "learn_more": "Learn more",
        "teaser_title": "Work with me",
        "teaser_sub": "Beyond the products, I take on fractional-CTO, advisory and engineering-leadership work — and I've hired and grown a lot of engineers.",
        "view_profile": "View full profile",
        "company_title": "iskeru",
        "company_p1": "iskeru is where I build and ship my own products. I like small software: it does one thing, you get it in a minute, and it doesn't need a manual.",
        "company_p2": "Everything is built for Brazil — Pix, boletos, Brazilian bank statements. lineu-ai is next.",
        "company_p3_pre": "iskeru is me — ",
        "company_p3_mid": ", Principal Engineer and ex-QuintoAndar (founding team), now building products and working as a fractional CTO and advisor.",
        "contact_title": "Contact",
        "contact_text": "Want to talk, ask a question or propose a partnership? Email ",
        # products
        "products_page_title": "Products — iskeru",
        "products_page_desc": "All iskeru products by area: Finance, AI Automation, Infrastructure, Construction, Events, Buildings — boletim, compute-admin, Cevem.Ai and more.",
        "products_eyebrow": "Products",
        "products_h1": "Focused tools, organized by area.",
        "products_lede": "iskeru builds independent products — some live, some on the way. Browse them by area below.",
        # about
        "about_title": "Moacyr Ricardo — Principal Engineer, Fractional CTO & Advisor",
        "about_desc": "Moacyr Ricardo — Principal Engineer, fractional CTO and advisor. One of QuintoAndar's first engineers, later director of engineering. 20 years in software.",
        "about_eyebrow": "Profile",
        "about_lede": "20 years writing software — from intern at a Campinas software house to director of engineering at QuintoAndar. Today I advise companies and startups and build my own products, usually with AI somewhere in the middle.",
        "bg_title": "Background",
        "bg_p1": "I've worked in software engineering for years, building production systems end to end — from backend to the final user experience. I was on the <strong>founding team at QuintoAndar</strong>, one of Latin America's largest proptechs, where I served as <strong>Director and Principal Engineer</strong>, working at scale with product and engineering teams to solve real problems for thousands of people.",
        "bg_p2_pre": "I work as an <strong>advisor to several companies and startups</strong>, helping teams make good technology, architecture and product decisions. In parallel, at ",
        "bg_p2_post": ", I apply that experience to build my own products: Cevem.Ai (invitations and RSVP), boletim (financial organization), minhabufunfa (personal finance) and, soon, lineu-ai.",
        "help_title": "How I can help",
        "help_intro": "We can start small — one conversation about architecture — or you can bring me in to run the whole project.",
        "help_list": [
            "<strong>Fractional CTO</strong> — engineering leadership, hiring and team building, and technical direction, part-time.",
            "<strong>Advisory</strong> — ongoing support to founders and teams on technology, architecture and product.",
            "<strong>Custom development</strong> — complete solutions end to end, with a focus on <strong>AI services</strong> and integrations.",
        ],
        "help_cta": "Want to talk about a project? ",
        "press_title": "Press & talks",
        "press_intro": "At QuintoAndar I went by my surname — Moacyr Pereira, or Pereira Neto — so that’s the name you’ll find in the book and talks from those years. Today I go by Moacyr Ricardo.",
        "press_cited": "as",
        "press_read": {"NewsArticle": "Read the article", "Book": "About the book", "VideoObject": "Watch the talk"},
        "footer_owner": "Moacyr Ricardo Pereira Neto",
        "privacy_owner": "iskeru.com is run by Moacyr Ricardo Pereira Neto.",
        "find_title": "Where to find me",
        "headline": "Principal Engineer · Fractional CTO & Advisor · Founding team, ex-QuintoAndar",
        "open_chip": "Open to advisory & collaboration",
        "lead_title": "Leadership & team building",
        "lead_sub": "Scaling engineering means scaling people — I hire, grow and coach engineers, and the leaders who run their teams.",
        "cap_title": "Capabilities",
        "cap_sub": "What I build with — the areas I go deep in.",
        "exp_title": "Experience",
        "exp_intro": "I started as an intern in 2006 and worked on biometric access control and fleet management before joining QuintoAndar in March 2013 as one of its first engineers. I helped build the foundation that took it from a few listings a month to thousands of visits a week. Over the next twelve years I went through almost every rung of engineering and hired more than 200 engineers.",
        "exp_motto": "I like getting things done — then doing them again, better.",
        "work_title": "Selected work",
        "work_sub": "Products I've designed and built at iskeru.",
        "oss_title": "Open source",
        "oss_sub": "A few public projects — building blocks behind the products.",
        "oss_all": "See all projects on GitHub",
        "view_gh": "View on GitHub",
        # fractional CTO service page
        "fcto_title": "Fractional CTO for Hire — Engineering Leadership On Demand | iskeru",
        "fcto_desc": "Fractional CTO for hire: part-time engineering leadership, hiring and technical direction from a founding-team Principal Engineer. Advisory too.",
        "fcto_eyebrow": "Fractional CTO",
        "fcto_h1": "Fractional CTO for hire",
        "fcto_lede": "Part-time engineering leadership for startups and companies that need senior technical direction without a full-time hire. I set architecture, build and grow teams, and keep delivery on track.",
        "fcto_what_title": "What a fractional CTO does for you",
        "fcto_what_p": "As your fractional CTO I own the technical direction: architecture and roadmap decisions, hiring and team building, code and delivery quality, and the hard build-vs-buy and AI calls — engineering leadership on demand, scaled to what you actually need.",
        "fcto_proof_title": "Leadership proof, not just a title",
        "fcto_proof_p": "I was on the founding team at QuintoAndar, one of Latin America's largest proptechs, as Director and Principal Engineer — helping scale engineering to 15+ teams and 200+ services, and hiring and growing the people who run them.",
        "fcto_cta": "Talk about a fractional CTO engagement",
        "fcto_faq": [
            {"q": "How much does a fractional CTO cost?",
             "a": "A fractional CTO is paid for part-time involvement — typically a monthly retainer scoped to a set number of days per month — so you get senior engineering leadership at a fraction of a full-time CTO salary. Scope and rate are agreed up front based on the days you need; email contato@iskeru.com for a quote."},
            {"q": "What is the difference between a fractional CTO and an advisor?",
             "a": "An advisor gives periodic guidance; a fractional CTO is accountable for execution. As your fractional CTO I make and own technical decisions, lead hiring, and drive delivery — part-time but hands-on — rather than only reviewing from the outside."},
            {"q": "When should a startup hire a fractional CTO?",
             "a": "When you need senior technical direction — architecture, hiring, delivery — but cannot yet justify or fill a full-time CTO role. It is ideal for early-stage startups, non-technical founders, and teams between technical leaders."},
            {"q": "What does a fractional CTO engagement include?",
             "a": "Typically: technical strategy and architecture, the engineering hiring plan and interviews, delivery oversight, and decisions on tooling, AI and build-vs-buy. The exact scope is tailored to your stage and reviewed as you grow."},
        ],
        # custom development service page
        "cdev_title": "Custom Software & Project Development (AI-focused) | iskeru",
        "cdev_desc": "Custom software and project development, end to end — AI services, integrations and extraction pipelines built by a Principal Engineer. Get a quote.",
        "cdev_eyebrow": "Custom development",
        "cdev_h1": "Custom project development",
        "cdev_lede": "End-to-end custom software development for companies and startups — from a scoped project to a long-running build — with a focus on AI services, integrations and turning messy data into structured systems.",
        "cdev_what_title": "Custom software development, end to end",
        "cdev_what_p": "I take projects from idea to production: backend, integrations and the final user experience. The focus is AI services — LLM-powered features, extraction pipelines that turn PDFs and statements into structured data — plus payment flows (Pix, boletos) and third-party API integrations.",
        "cdev_proof_title": "Built and shipped, not just specced",
        "cdev_proof_p": "I build my own products at iskeru — boletim, minhabufunfa, Cevem.Ai and lineu-ai — on top of 18 years shipping production systems and founding-team experience at QuintoAndar. Custom projects get the same end-to-end engineering.",
        "cdev_cta": "Scope a custom development project",
        "cdev_faq": [
            {"q": "How do you scope a custom software project?",
             "a": "We start with a short discovery to pin down the problem, the must-have outcomes and the constraints, then I propose a phased plan with a clear first milestone. Scoping is deliberately small at first so we validate direction before committing to a full build."},
            {"q": "Do you build AI and LLM-powered features?",
             "a": "Yes — AI services are the core focus: LLM-powered features, document and statement extraction pipelines, and automation. I have shipped these in production (for example reading bank statements and boletos into structured data) rather than only prototyping them."},
            {"q": "Can you work with my existing team and codebase?",
             "a": "Yes. I can deliver a project end to end on my own or embed with your team — reviewing the codebase, setting up architecture and integrations, and leaving it maintainable. This pairs naturally with fractional-CTO engagements."},
            {"q": "What does a custom development project cost?",
             "a": "It depends on scope. Small, well-defined projects are quoted as a fixed phase; larger or evolving builds run on a time basis with milestones. After the discovery call you get a written scope and estimate — email contato@iskeru.com to start."},
        ],
        # privacy / cookie policy
        "privacy_title": "Privacy & Cookie Policy — iskeru",
        "privacy_desc": "How iskeru.com uses Google Analytics 4 with Consent Mode, the cookies it sets, and how to withdraw your consent.",
        "privacy_eyebrow": "Privacy",
        "privacy_h1": "Privacy & cookie policy",
        "privacy_lede": "This page explains how iskeru.com measures traffic, the cookies involved, and how you stay in control of your consent.",
        "privacy_analytics_title": "Analytics",
        "privacy_analytics_p": "We use Google Analytics 4 (GA4) to understand how visitors use the site — page views, sessions and basic on-site behaviour — so we can improve it. Analytics runs only after you accept, via Google Consent Mode v2: until then no analytics cookies are set and no analytics data is sent.",
        "privacy_cookies_title": "Cookies we set",
        "privacy_cookies_p": "When you accept, GA4 sets first-party cookies (<code>_ga</code> and <code>_ga_*</code>) used to distinguish visitors and sessions. We do not use advertising or remarketing cookies — ad signals stay disabled. Your accept/decline choice is stored locally in your browser (<code>iskeru_consent</code>) so we don't ask again on every page.",
        "privacy_withdraw_title": "Withdrawing consent",
        "privacy_withdraw_p": "You can withdraw consent at any time by clearing this site's cookies and local storage in your browser (Settings → Privacy, or DevTools → Application → Storage). The consent banner will then reappear and analytics stays disabled until you accept again.",
        "privacy_contact_pre": "Questions about privacy? Email ",
        # 404
        "nf_title": "Page not found — iskeru",
        "nf_desc": "The page you were looking for doesn't exist. Head back to the iskeru home page or browse the products.",
        "nf_eyebrow": "404",
        "nf_h1": "This page doesn't exist.",
        "nf_lede": "The address you followed may be broken or the page may have moved. Try the home page or the products below.",
        "nf_home": "Go to home",
        "nf_products": "See products",
    },
    "pt": {
        "footer_note": "Produtos digitais que simplificam o dia a dia.",
        "skip": "Pular para o conteúdo",
        # cookie-consent banner (spec 004)
        "consent_title": "Sua privacidade importa",
        "consent_body": "Usamos cookies de analytics para entender como o site é usado e melhorá-lo. Eles só são criados se você aceitar.",
        "consent_accept": "Aceitar",
        "consent_decline": "Recusar",
        "consent_privacy": "Política de privacidade",
        "home_title": "iskeru — produtos digitais que simplificam o dia a dia",
        "home_desc": "A iskeru cria produtos digitais focados em finanças, automação com IA, obras e eventos — boletim, hive, obralog, Cevem.Ai e mais.",
        "hero_h1": "Produtos pequenos pra resolver chatices do dia a dia.",
        "hero_lede": "De extrato bancário a convite de festa. A iskeru é onde eu construo meus próprios produtos — cada um resolve uma coisa só, tem seu endereço e anda no seu ritmo.",
        "btn_products": "Ver produtos",
        "btn_about": "Sobre a iskeru",
        "products_title": "Os produtos",
        "products_sub": "Cada um no seu endereço.",
        "learn_more": "Saiba mais",
        "teaser_title": "Trabalhe comigo",
        "teaser_sub": "Além dos produtos, atuo como CTO fracional, advisor e em liderança de engenharia — e já contratei e desenvolvi muitos engenheiros.",
        "view_profile": "Ver perfil completo",
        "company_title": "A iskeru",
        "company_p1": "A iskeru é onde eu construo e lanço meus produtos. Prefiro software pequeno: faz uma coisa só, dá pra entender em um minuto e não pede manual.",
        "company_p2": "Tudo pensado pro Brasil — Pix, boleto, extrato de banco brasileiro. O próximo é o lineu-ai.",
        "company_p3_pre": "A iskeru sou eu — ",
        "company_p3_mid": ", Principal Engineer e ex-QuintoAndar (time fundador), hoje criando produtos e atuando como CTO fracional e advisor.",
        "contact_title": "Contato",
        "contact_text": "Quer conversar, tirar uma dúvida ou propor uma parceria? Escreve pra ",
        "products_page_title": "Produtos — iskeru",
        "products_page_desc": "Produtos da iskeru por área: Finanças, Automação com IA, Infraestrutura, Obras, Eventos e Condomínios — boletim, compute-admin, Cevem.Ai e mais.",
        "products_eyebrow": "Produtos",
        "products_h1": "Ferramentas focadas, organizadas por área.",
        "products_lede": "A iskeru constrói produtos independentes — alguns já no ar, outros a caminho. Conheça-os por área abaixo.",
        "about_title": "Moacyr Ricardo — Principal Engineer, CTO Fracional e Advisor",
        "about_desc": "Moacyr Ricardo — Principal Engineer, CTO fracional e advisor. Um dos primeiros engenheiros do QuintoAndar e depois diretor. 20 anos de software.",
        "about_eyebrow": "Perfil",
        "about_lede": "20 anos escrevendo software — de estagiário numa software house em Campinas a diretor de engenharia no QuintoAndar. Hoje assessoro empresas e startups e construo meus próprios produtos, quase sempre com IA no meio.",
        "bg_title": "Trajetória",
        "bg_p1": "Atuo com engenharia de software há anos, construindo sistemas de produção de ponta a ponta — do backend à experiência final do usuário. Fiz parte do <strong>time fundador da QuintoAndar</strong>, uma das maiores proptechs da América Latina, onde atuei como <strong>Diretor e Principal Engineer</strong>, trabalhando em escala com times de produto e engenharia para resolver problemas reais de milhares de pessoas.",
        "bg_p2_pre": "Atuo como <strong>advisor de várias empresas e startups</strong>, ajudando times a tomar boas decisões de tecnologia, arquitetura e produto. Em paralelo, na ",
        "bg_p2_post": ", aplico essa experiência para criar produtos próprios: o Cevem.Ai (convites e RSVP), o boletim (organização financeira), o minhabufunfa (finanças pessoais) e, em breve, o lineu-ai.",
        "help_title": "Como posso ajudar",
        "help_intro": "Dá pra começar pequeno — uma conversa sobre arquitetura — ou me trazer pra tocar o projeto inteiro.",
        "help_list": [
            "<strong>CTO Fracional</strong> — liderança de engenharia, contratação e formação de times, e direção técnica, em meio período.",
            "<strong>Advisory</strong> — apoio contínuo a fundadores e times em tecnologia, arquitetura e produto.",
            "<strong>Desenvolvimento sob medida</strong> — soluções completas de ponta a ponta, com foco em <strong>serviços de IA</strong> e integrações.",
        ],
        "help_cta": "Quer conversar sobre um projeto? ",
        "press_title": "Imprensa e palestras",
        "press_intro": "No QuintoAndar eu usava o sobrenome — Moacyr Pereira, ou Pereira Neto —, e é assim que apareço no livro e nas palestras daquela época. Hoje uso Moacyr Ricardo.",
        "press_cited": "como",
        "press_read": {"NewsArticle": "Ler a matéria", "Book": "Sobre o livro", "VideoObject": "Assistir"},
        "footer_owner": "Moacyr Ricardo Pereira Neto",
        "privacy_owner": "O iskeru.com é mantido por Moacyr Ricardo Pereira Neto.",
        "find_title": "Onde me encontrar",
        "headline": "Principal Engineer · CTO Fracional & Advisor · Time fundador, ex-QuintoAndar",
        "open_chip": "Aberto a advisory e colaborações",
        "lead_title": "Liderança & formação de times",
        "lead_sub": "Escalar engenharia é escalar pessoas — eu contrato, desenvolvo e faço coaching de engenheiros e dos líderes que tocam os times.",
        "cap_title": "Capacidades",
        "cap_sub": "Com o que eu construo — as áreas em que vou fundo.",
        "exp_title": "Experiência",
        "exp_intro": "Comecei como estagiário em 2006 e passei por controle de acesso com biometria e gestão de frota antes de entrar no QuintoAndar, em março de 2013, como um dos primeiros engenheiros. Ajudei a construir a base que levou a empresa de poucos anúncios por mês a milhares de visitas por semana. Nos quase 12 anos seguintes passei por quase todos os degraus da engenharia e contratei mais de 200 engenheiros.",
        "exp_motto": "Gosto de fazer as coisas acontecerem — e depois fazer de novo, melhor.",
        "work_title": "Trabalhos selecionados",
        "work_sub": "Produtos que desenhei e construí na iskeru.",
        "oss_title": "Código aberto",
        "oss_sub": "Alguns projetos públicos — peças por trás dos produtos.",
        "oss_all": "Ver todos os projetos no GitHub",
        "view_gh": "Ver no GitHub",
        # fractional CTO service page
        "fcto_title": "CTO Fracional — Liderança de Engenharia Sob Demanda | iskeru",
        "fcto_desc": "CTO Fracional: liderança de engenharia, contratação e direção técnica em meio período, com um Principal Engineer de time fundador. Advisory também.",
        "fcto_eyebrow": "CTO Fracional",
        "fcto_h1": "CTO Fracional",
        "fcto_lede": "Liderança de engenharia em meio período para startups e empresas que precisam de direção técnica sênior sem uma contratação full-time. Defino arquitetura, formo e desenvolvo times e mantenho a entrega no rumo.",
        "fcto_what_title": "O que um CTO fracional faz por você",
        "fcto_what_p": "Como seu CTO fracional eu assumo a direção técnica: decisões de arquitetura e roadmap, contratação e formação de time, qualidade de código e de entrega, e as decisões difíceis de build-vs-buy e de IA — liderança de engenharia sob demanda, no tamanho que você realmente precisa.",
        "fcto_proof_title": "Liderança comprovada, não só um título",
        "fcto_proof_p": "Fiz parte do time fundador da QuintoAndar, uma das maiores proptechs da América Latina, como Diretor e Principal Engineer — ajudando a escalar a engenharia para 15+ times e 200+ serviços, e contratando e desenvolvendo as pessoas que tocam esses times.",
        "fcto_cta": "Conversar sobre um trabalho de CTO fracional",
        "fcto_faq": [
            {"q": "Quanto custa um CTO fracional?",
             "a": "Um CTO fracional é remunerado pela atuação em meio período — em geral um valor mensal dimensionado por uma quantidade de dias por mês — então você tem liderança de engenharia sênior por uma fração do salário de um CTO full-time. Escopo e valor são combinados antes, conforme os dias necessários; escreva para contato@iskeru.com para um orçamento."},
            {"q": "Qual a diferença entre um CTO fracional e um advisor?",
             "a": "Um advisor dá orientação pontual; um CTO fracional é responsável pela execução. Como seu CTO fracional eu tomo e assumo as decisões técnicas, lidero a contratação e conduzo a entrega — em meio período, mas mão na massa — e não apenas reviso de fora."},
            {"q": "Quando uma startup deve contratar um CTO fracional?",
             "a": "Quando precisa de direção técnica sênior — arquitetura, contratação, entrega — mas ainda não justifica ou não consegue preencher um CTO full-time. É ideal para startups em estágio inicial, fundadores não técnicos e times entre líderes técnicos."},
            {"q": "O que está incluído em um trabalho de CTO fracional?",
             "a": "Em geral: estratégia técnica e arquitetura, plano de contratação de engenharia e entrevistas, acompanhamento de entrega e decisões sobre ferramentas, IA e build-vs-buy. O escopo exato é ajustado ao seu estágio e revisado conforme você cresce."},
        ],
        # custom development service page
        "cdev_title": "Desenvolvimento de Software e Projetos Sob Medida (foco em IA) | iskeru",
        "cdev_desc": "Desenvolvimento de software e projetos sob medida, ponta a ponta — serviços de IA, integrações e pipelines de extração, por um Principal Engineer.",
        "cdev_eyebrow": "Desenvolvimento",
        "cdev_h1": "Desenvolvimento de projetos sob medida",
        "cdev_lede": "Desenvolvimento de software sob medida, de ponta a ponta, para empresas e startups — de um projeto pontual a um build de longo prazo — com foco em serviços de IA, integrações e em transformar dados bagunçados em sistemas estruturados.",
        "cdev_what_title": "Desenvolvimento de software sob medida, ponta a ponta",
        "cdev_what_p": "Levo projetos da ideia à produção: backend, integrações e a experiência final do usuário. O foco são serviços de IA — recursos com LLMs, pipelines de extração que transformam PDFs e extratos em dados estruturados — além de fluxos de pagamento (Pix, boletos) e integrações com APIs de terceiros.",
        "cdev_proof_title": "Construído e lançado, não só especificado",
        "cdev_proof_p": "Construo meus próprios produtos na iskeru — boletim, minhabufunfa, Cevem.Ai e lineu-ai — sobre 18 anos lançando sistemas de produção e a experiência de time fundador na QuintoAndar. Projetos sob medida recebem a mesma engenharia de ponta a ponta.",
        "cdev_cta": "Especificar um projeto de desenvolvimento sob medida",
        "cdev_faq": [
            {"q": "Como você define o escopo de um projeto sob medida?",
             "a": "Começamos com uma descoberta curta para delimitar o problema, os resultados essenciais e as restrições; então proponho um plano em fases com um primeiro marco claro. O escopo inicial é propositalmente pequeno, para validar a direção antes de comprometer um build completo."},
            {"q": "Você desenvolve recursos com IA e LLMs?",
             "a": "Sim — serviços de IA são o foco principal: recursos com LLMs, pipelines de extração de documentos e extratos, e automação. Já coloquei isso em produção (por exemplo, lendo extratos bancários e boletos em dados estruturados), e não apenas em protótipo."},
            {"q": "Você trabalha com meu time e código existentes?",
             "a": "Sim. Posso entregar um projeto de ponta a ponta sozinho ou me integrar ao seu time — revisando o código, definindo arquitetura e integrações e deixando tudo sustentável. Isso combina naturalmente com trabalhos de CTO fracional."},
            {"q": "Quanto custa um projeto de desenvolvimento sob medida?",
             "a": "Depende do escopo. Projetos pequenos e bem definidos são orçados como uma fase de valor fechado; builds maiores ou em evolução rodam por tempo com marcos. Após a conversa de descoberta você recebe um escopo e estimativa por escrito — escreva para contato@iskeru.com para começar."},
        ],
        # privacy / cookie policy
        "privacy_title": "Política de Privacidade e Cookies — iskeru",
        "privacy_desc": "Como o iskeru.com usa o Google Analytics 4 com Consent Mode, os cookies que utiliza e como retirar o seu consentimento.",
        "privacy_eyebrow": "Privacidade",
        "privacy_h1": "Política de privacidade e cookies",
        "privacy_lede": "Esta página explica como o iskeru.com mede o tráfego, os cookies envolvidos e como você mantém o controle do seu consentimento.",
        "privacy_analytics_title": "Analytics",
        "privacy_analytics_p": "Usamos o Google Analytics 4 (GA4) para entender como as pessoas usam o site — visualizações de página, sessões e comportamento básico — para poder melhorá-lo. O analytics só roda depois que você aceita, via Google Consent Mode v2: até lá nenhum cookie de analytics é criado e nenhum dado é enviado.",
        "privacy_cookies_title": "Cookies que utilizamos",
        "privacy_cookies_p": "Ao aceitar, o GA4 cria cookies primários (<code>_ga</code> e <code>_ga_*</code>) usados para distinguir visitantes e sessões. Não usamos cookies de publicidade ou remarketing — os sinais de anúncios permanecem desativados. Sua escolha de aceitar/recusar fica guardada localmente no navegador (<code>iskeru_consent</code>), para não perguntarmos de novo a cada página.",
        "privacy_withdraw_title": "Retirar o consentimento",
        "privacy_withdraw_p": "Você pode retirar o consentimento a qualquer momento limpando os cookies e o armazenamento local deste site no seu navegador (Configurações → Privacidade, ou DevTools → Application → Storage). O banner de consentimento reaparecerá e o analytics permanece desativado até você aceitar novamente.",
        "privacy_contact_pre": "Dúvidas sobre privacidade? Escreva para ",
        # 404
        "nf_title": "Página não encontrada — iskeru",
        "nf_desc": "A página que você procurava não existe. Volte para a página inicial da iskeru ou conheça os produtos.",
        "nf_eyebrow": "404",
        "nf_h1": "Esta página não existe.",
        "nf_lede": "O endereço que você acessou pode estar quebrado ou a página pode ter mudado de lugar. Tente a página inicial ou os produtos abaixo.",
        "nf_home": "Ir para o início",
        "nf_products": "Ver produtos",
    },
}


# ----------------------------------------------------------------------------
# Icons (inline SVG, Lucide-style line icons + brand fills; MIT-licensed art)
# ----------------------------------------------------------------------------

CAT_ICON = {"finance": "banknote", "automation": "plug", "meetings": "users", "infra": "shield",
            "construction": "building", "events": "calendar", "buildings": "building"}
HELP_ICONS = ["users", "compass", "code"]

ICONS = {
    "check": ("line", '<polyline points="20 6 9 17 4 12"/>'),
    "arrow-right": ("line", '<line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/>'),
    "menu": ("line", '<line x1="4" y1="6" x2="20" y2="6"/><line x1="4" y1="12" x2="20" y2="12"/><line x1="4" y1="18" x2="20" y2="18"/>'),
    "file-text": ("line", '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><polyline points="10 9 9 9 8 9"/>'),
    "wallet": ("line", '<path d="M21 12V7H5a2 2 0 0 1 0-4h14v4"/><path d="M3 5v14a2 2 0 0 0 2 2h16v-5"/><path d="M18 12a2 2 0 0 0 0 4h4v-4Z"/>'),
    "sparkles": ("line", '<path d="m12 3-1.9 5.8a2 2 0 0 1-1.3 1.3L3 12l5.8 1.9a2 2 0 0 1 1.3 1.3L12 21l1.9-5.8a2 2 0 0 1 1.3-1.3L21 12l-5.8-1.9a2 2 0 0 1-1.3-1.3Z"/>'),
    "calendar": ("line", '<rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/>'),
    "package": ("line", '<path d="m7.5 4.27 9 5.15"/><path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="M3.3 7 12 12l8.7-5"/><path d="M12 22V12"/>'),
    "banknote": ("line", '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2"/><path d="M6 12h.01"/><path d="M18 12h.01"/>'),
    "building": ("line", '<path d="M6 22V4a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v18Z"/><path d="M6 12H4a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h2"/><path d="M18 9h2a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-2"/><path d="M10 6h4"/><path d="M10 10h4"/><path d="M10 14h4"/><path d="M10 18h4"/>'),
    "compass": ("line", '<circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>'),
    "search": ("line", '<circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>'),
    "code": ("line", '<polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/>'),
    "download": ("line", '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/>'),
    "mail": ("line", '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 5L2 7"/>'),
    "cpu": ("line", '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 2v2"/><path d="M15 2v2"/><path d="M9 20v2"/><path d="M15 20v2"/><path d="M2 9h2"/><path d="M2 15h2"/><path d="M20 9h2"/><path d="M20 15h2"/>'),
    "mic": ("line", '<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10v1a7 7 0 0 0 14 0v-1"/><line x1="12" y1="18" x2="12" y2="22"/>'),
    "plug": ("line", '<path d="M12 22v-5"/><path d="M9 8V2"/><path d="M15 8V2"/><path d="M18 8v5a4 4 0 0 1-4 4h-4a4 4 0 0 1-4-4V8Z"/>'),
    "filter": ("line", '<polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/>'),
    "credit-card": ("line", '<rect x="2" y="5" width="20" height="14" rx="2"/><line x1="2" y1="10" x2="22" y2="10"/>'),
    "shield": ("line", '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'),
    "layers": ("line", '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>'),
    "users": ("line", '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>'),
    "user-plus": ("line", '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><line x1="19" y1="8" x2="19" y2="14"/><line x1="22" y1="11" x2="16" y2="11"/>'),
    "trending-up": ("line", '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>'),
    "github": ("fill", '<path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/>'),
    "linkedin": ("fill", '<path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 0 1-2.063-2.065 2.064 2.064 0 1 1 2.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>'),
}


def icon(name, cls="icon"):
    kind, body = ICONS[name]
    if kind == "fill":
        return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="currentColor" '
                f'aria-hidden="true">{body}</svg>')
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
            f'aria-hidden="true">{body}</svg>')


# ----------------------------------------------------------------------------
# Structured data (JSON-LD)
# ----------------------------------------------------------------------------
# Each page emits a site-wide Person plus, on the service pages, a Service node
# (provider -> the Person) and a FAQPage. Everything is serialized with
# json.dumps so quoting/escaping is correct by construction — never hand-built.

KNOWS_ABOUT = {
    "en": ["Software architecture", "Artificial intelligence", "LLM integrations",
           "Engineering leadership", "Fintech", "Payment systems", "Pix"],
    "pt": ["Arquitetura de software", "Inteligência artificial", "Integrações com LLMs",
           "Liderança de engenharia", "Fintech", "Sistemas de pagamento", "Pix"],
}

# Third-party mentions shown on /about/ ("Press & talks") and emitted as Person.subjectOf.
# `cited_as` is the name the source uses (QuintoAndar-era sources use the surname:
# "Moacyr Pereira Neto" in the book, "Moacyr Pereira" at SECOMP).
# `quote` is verbatim from the source (always pt-BR), except for [bracketed] editorial
# insertions; `quote_en` translates it for the EN page. Both are trusted HTML (links allowed). Items without a verified quote show `blurb` instead. A logo is used when
# assets/press/<slug>.{svg,png,webp,jpg} exists; otherwise the outlet name is set as text.
PRESS = [
    {"slug": "mit-tech-review", "type": "NewsArticle", "date": "2026-10-21",
     "outlet": "MIT Technology Review Brasil", "title": "IAs made in Brazil",
     "url": "https://mittechreview.com.br/ias-made-in-brazil/",
     "author": "Bibiana Maia da Silva", "publisher": "MIT Technology Review Brasil",
     "cited_as": "Moacyr Ricardo",
     "quote": "A dupla [Gabriela e Mariana, da <a href=\"https://liatax.com.br\" target=\"_blank\" rel=\"noopener\">liatax.com.br</a>] também trouxe o CTO "
              "Moacyr Ricardo que passou pelo QuintoAndar.",
     "quote_en": "The duo [Gabriela and Mariana, of <a href=\"https://liatax.com.br\" target=\"_blank\" rel=\"noopener\">liatax.com.br</a>] also brought in "
                 "CTO Moacyr Ricardo, who came from QuintoAndar."},
    {"slug": "pipeline-valor", "type": "NewsArticle", "date": "2026-06",
     "outlet": "Pipeline · Valor Econômico",
     "title": "Strattum atrai OneVC e Maya para preparar empresas para a era da IA",
     "url": "https://pipelinevalor.globo.com/startups/noticia/strattum-atrai-onevc-e-maya-para-preparar-empresas-para-a-era-da-ia.ghtml",
     "publisher": "Pipeline (Valor Econômico)", "cited_as": "Moacyr Ricardo",
     "blurb": {"en": "Coverage of Strattum’s US$3.2M pre-seed round, co-led by OneVC and Maya Capital.",
               "pt": "A rodada pre-seed de US$ 3,2 milhões da Strattum, liderada pela OneVC e pela Maya Capital."}},
    {"slug": "da-ideia-ao-bilhao", "type": "Book", "date": "2020-09-28",
     "outlet": "Da ideia ao bilhão", "title": "Da ideia ao bilhão",
     "url": "https://www.companhiadasletras.com.br/9788582851135-da-ideia-ao-bilhao-4855/p",
     "author": "Daniel Bergamasco", "publisher": "Portfolio-Penguin",
     "cited_as": "Moacyr Pereira Neto", "locator": "p. 30",
     "quote": "…alguns jovens talentosos, como Moacyr Pereira Neto, aluno da Unicamp, que entrou "
              "na função de desenvolvedor. […] Anos depois, nos tempos de fartura, Moacyr virou "
              "head de engenharia, acima de mais de 140 profissionais.",
     "quote_en": "…a few talented young people, like Moacyr Pereira Neto, a Unicamp student who "
                 "joined as a developer. […] Years later, in the boom years, Moacyr became head "
                 "of engineering, over more than 140 people.",
     "byline": "Daniel Bergamasco · Portfolio-Penguin"},
    {"slug": "secomp-unicamp", "type": "VideoObject", "date": "2020-09-22",
     "outlet": "SECOMP Unicamp", "title": "SECOMP 2020 — Abertura",
     "url": "https://www.youtube.com/watch?v=fHXR0CGqRpw", "cited_as": "Moacyr Pereira",
     # Google's VideoObject checks require uploadDate + thumbnailUrl, and want
     # description + embedUrl/contentUrl (Search Console flagged them). From YouTube.
     "video": {"uploadDate": "2020-09-22T05:15:38-07:00",
               "thumbnailUrl": "https://i.ytimg.com/vi/fHXR0CGqRpw/maxresdefault.jpg",
               "embedUrl": "https://www.youtube.com/embed/fHXR0CGqRpw"},
     "blurb": {"en": "Opening session of Unicamp’s Computing Week, a student-run event.",
               "pt": "Abertura da Semana da Computação da Unicamp, organizada pelos alunos."}},
]

PERSON_ID = SITE + "/about/#person"


def person_ld(lang, mentions=False):
    """The site-wide Person node. Referenced by @id from Service providers.
    With mentions=True (the about page) it also lists third-party works about the
    person as subjectOf, built from the same PRESS data the page renders."""
    job_title = ("Principal Engineer, Fractional CTO & Advisor" if lang == "en"
                 else "Principal Engineer, CTO Fracional e Advisor")
    node = {
        "@type": "Person",
        "@id": PERSON_ID,
        "name": PERSON_NAME,
        "alternateName": PERSON_ALT_NAMES,
        "givenName": "Moacyr",
        "additionalName": "Ricardo",
        "familyName": "Pereira Neto",
        "url": SITE + ROUTES["about"][lang],
        "jobTitle": job_title,
        "image": SITE + "/assets/moacyr.jpg",
        "sameAs": [LINKEDIN, GITHUB],
        "knowsAbout": KNOWS_ABOUT[lang],
        "worksFor": {"@type": "Organization", "name": "iskeru", "url": SITE},
        "alumniOf": {"@type": "Organization", "name": "QuintoAndar",
                     "url": "https://www.quintoandar.com.br"},
    }
    if mentions:
        node["subjectOf"] = [press_ld(x) for x in PRESS]
    return node


def press_ld(x):
    """A third-party work mentioning the person (book, article or video)."""
    node = {"@type": x["type"], "name": x["title"], "url": x["url"],
            "datePublished": x["date"], "inLanguage": "pt-BR"}
    if x.get("author"):
        node["author"] = {"@type": "Person", "name": x["author"]}
    if x.get("publisher"):
        node["publisher"] = {"@type": "Organization", "name": x["publisher"]}
    if x["type"] == "VideoObject":
        node.update(x["video"])
        node["description"] = plain(x["blurb"]["pt"])
    return node


def service_ld(name, service_type, desc, url):
    """A ProfessionalService offered by the Person, for a service page."""
    return {
        "@type": "ProfessionalService",
        "name": name,
        "serviceType": service_type,
        "description": desc,
        "url": url,
        "provider": {"@id": PERSON_ID},
        "areaServed": [
            {"@type": "Country", "name": "Brazil"},
            {"@type": "AdministrativeArea", "name": "Remote / Worldwide"},
        ],
    }


def faq_ld(faqs):
    """A FAQPage node from a list of {q, a} dicts (eligible for FAQ rich results)."""
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": f["q"],
             "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
            for f in faqs
        ],
    }


def ld_script(nodes):
    """Render one ld+json <script> wrapping the given nodes in an @graph.

    Drops any None entries so callers can pass optional nodes inline. Returns ""
    when there is nothing to emit. json.dumps handles all escaping."""
    graph = [n for n in nodes if n]
    if not graph:
        return ""
    doc = {"@context": "https://schema.org", "@graph": graph}
    payload = json.dumps(doc, ensure_ascii=False, indent=2)
    return f'  <script type="application/ld+json">\n{payload}\n  </script>\n'


# ----------------------------------------------------------------------------
# Rendering helpers
# ----------------------------------------------------------------------------

def ga_head():
    """GA4 gtag.js behind Google Consent Mode v2, injected at the very top of
    <head>. Returns "" when GA_MEASUREMENT_ID is empty so the build stays clean.

    Order is strict and load-bearing (spec 004, Decision #2/#3):
      1. Consent Mode defaults — analytics_storage denied — MUST run before the
         tag loads, or Consent Mode does nothing. A stored 'granted' choice is
         replayed here so returning visitors keep analytics on before config runs.
      2. The gtag.js tag, then js()/config() with the config call host-gated to
         iskeru.com so localhost/preview builds send nothing to GA.
    """
    if not GA_MEASUREMENT_ID:
        return ""
    gid = GA_MEASUREMENT_ID
    return f"""  <!-- Google Consent Mode v2 — analytics denied by default (GDPR/ePrivacy/LGPD) -->
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('consent', 'default', {{
      'ad_storage': 'denied',
      'ad_user_data': 'denied',
      'ad_personalization': 'denied',
      'analytics_storage': 'denied',
      'wait_for_update': 500
    }});
    try {{
      if (localStorage.getItem('iskeru_consent') === 'granted') {{
        gtag('consent', 'update', {{ 'analytics_storage': 'granted' }});
      }}
    }} catch (e) {{}}
  </script>
  <script async src="https://www.googletagmanager.com/gtag/js?id={gid}"></script>
  <script>
    gtag('js', new Date());
    if (location.hostname === 'iskeru.com') {{
      gtag('config', '{gid}');
    }}
  </script>
"""


def consent_banner(lang):
    """Minimal, self-contained bilingual cookie-consent banner (spec 004,
    Decision #4). Returns "" when GA_MEASUREMENT_ID is empty (no analytics, no
    banner). Accept flips analytics_storage to 'granted' via Consent Mode
    update and persists the choice; Decline persists 'denied'. The choice is
    stored in localStorage ('iskeru_consent'); once made, the banner never
    shows again (and a stored 'granted' is replayed in ga_head()). Zero
    dependency — inline <style>/<script>, no CMP library."""
    if not GA_MEASUREMENT_ID:
        return ""
    t = T[lang]
    privacy_url = ROUTES["privacy"][lang]
    return f"""  <div id="consent-banner" class="consent-banner" role="dialog" aria-live="polite" aria-label="{t['consent_title']}" hidden>
    <div class="consent-inner">
      <p class="consent-text"><strong>{t['consent_title']}.</strong> {t['consent_body']} <a href="{privacy_url}">{t['consent_privacy']}</a></p>
      <div class="consent-actions">
        <button type="button" id="consent-accept" class="btn btn-primary">{t['consent_accept']}</button>
        <button type="button" id="consent-decline" class="btn btn-ghost">{t['consent_decline']}</button>
      </div>
    </div>
  </div>
  <style>
    .consent-banner{{position:fixed;left:0;right:0;bottom:0;z-index:1000;background:var(--surface);border-top:1px solid var(--border);box-shadow:0 -8px 40px -12px rgba(0,0,0,.6);}}
    .consent-banner[hidden]{{display:none;}}
    .consent-inner{{max-width:1080px;margin:0 auto;padding:16px 20px;display:flex;gap:16px;align-items:center;justify-content:space-between;flex-wrap:wrap;}}
    .consent-text{{margin:0;font-size:14px;line-height:1.5;max-width:64ch;color:var(--text);}}
    .consent-actions{{display:flex;gap:8px;flex-shrink:0;}}
  </style>
  <script>
    (function () {{
      var banner = document.getElementById('consent-banner');
      if (!banner) return;
      var stored = null;
      try {{ stored = localStorage.getItem('iskeru_consent'); }} catch (e) {{}}
      if (!stored) {{ banner.hidden = false; }}
      function choose(v) {{
        try {{ localStorage.setItem('iskeru_consent', v); }} catch (e) {{}}
        if (v === 'granted' && typeof gtag === 'function') {{
          gtag('consent', 'update', {{ 'analytics_storage': 'granted' }});
        }}
        banner.hidden = true;
      }}
      var a = document.getElementById('consent-accept');
      var d = document.getElementById('consent-decline');
      if (a) a.addEventListener('click', function () {{ choose('granted'); }});
      if (d) d.addEventListener('click', function () {{ choose('denied'); }});
    }})();
  </script>
"""


def head(lang, key, title, desc, ld="", og_type="website"):
    canonical = SITE + ROUTES[key][lang]
    en_url = SITE + ROUTES[key]["en"]
    pt_url = SITE + ROUTES[key]["pt"]
    og_image = SITE + OG_IMAGE
    return f"""<!DOCTYPE html>
<html lang="{HTML_LANG[lang]}">
<head>
{ga_head()}  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
  <meta name="description" content="{desc}" />
  <link rel="canonical" href="{canonical}" />
  <link rel="alternate" hreflang="en" href="{en_url}" />
  <link rel="alternate" hreflang="pt-BR" href="{pt_url}" />
  <link rel="alternate" hreflang="x-default" href="{en_url}" />

  <meta property="og:type" content="{og_type}" />
  <meta property="og:site_name" content="iskeru" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:url" content="{canonical}" />
  <meta property="og:locale" content="{OG_LOCALE[lang]}" />
  <meta property="og:image" content="{og_image}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:image" content="{og_image}" />

  <link rel="icon" href="/favicon.svg" type="image/svg+xml" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="{STYLES_HREF}" />
{ld}</head>
<body>
  <a class="skip-link" href="#main">{T[lang]['skip']}</a>
"""


def header(lang, key):
    home = ROUTES["home"][lang]
    nav = NAV[lang]
    switch = []
    for l in LANGS:
        cls = ' class="active"' if l == lang else ""
        switch.append(f'<a href="{ROUTES[key][l]}"{cls}>{LANG_LABEL[l]}</a>')
    switch_html = '<span class="lang-switch">' + "\n          ".join(switch) + "</span>"
    return f"""  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="{home}" aria-label="iskeru">
        <span class="brand-mark" aria-hidden="true"></span>
        <span class="brand-name">iskeru</span>
      </a>
      <button class="nav-toggle" aria-label="Menu" aria-expanded="false" aria-controls="site-nav">
        {icon('menu', 'icon')}
      </button>
      <nav id="site-nav" class="site-nav" aria-label="{nav['products']}">
        <a href="{ROUTES['products'][lang]}">{nav['products']}</a>
        <a href="{ROUTES['fractional_cto'][lang]}">{nav['fractional_cto']}</a>
        <a href="{ROUTES['custom_dev'][lang]}">{nav['custom_dev']}</a>
        <a href="{ROUTES['posts'][lang]}">{nav['posts']}</a>
        <a href="{ROUTES['about'][lang]}">{nav['consulting']}</a>
        <a href="{home}#contact">{nav['contact']}</a>
        {switch_html}
      </nav>
    </div>
  </header>
"""


def footer(lang):
    nav = NAV[lang]
    home = ROUTES["home"][lang]
    return f"""  <footer class="site-footer">
    <div class="container footer-inner">
      <div>
        <span class="brand-name">iskeru</span>
        <p class="footer-note">{T[lang]['footer_note']}</p>
      </div>
      <nav class="footer-nav" aria-label="{nav['products']}">
        <a href="{ROUTES['products'][lang]}">{nav['products']}</a>
        <a href="{ROUTES['fractional_cto'][lang]}">{nav['fractional_cto']}</a>
        <a href="{ROUTES['custom_dev'][lang]}">{nav['custom_dev']}</a>
        <a href="{ROUTES['posts'][lang]}">{nav['posts']}</a>
        <a href="{ROUTES['about'][lang]}">{nav['consulting']}</a>
        <a href="{home}#contact">{nav['contact']}</a>
        <a href="{ROUTES['privacy'][lang]}">{nav['privacy']}</a>
      </nav>
      <p class="footer-copy">&copy; <span id="year">2026</span> iskeru · {T[lang]['footer_owner']}</p>
    </div>
  </footer>

  <script>
    var y = document.getElementById('year');
    if (y) y.textContent = new Date().getFullYear();
    var tg = document.querySelector('.nav-toggle');
    var nv = document.getElementById('site-nav');
    if (tg && nv) {{
      tg.addEventListener('click', function () {{
        var open = nv.classList.toggle('open');
        tg.setAttribute('aria-expanded', open);
      }});
    }}
    // Post images open in a dialog; without JS the link still opens the file in a new tab.
    var imgs = document.querySelectorAll('a.post-img');
    if (imgs.length && window.HTMLDialogElement) {{
      var dlg = document.createElement('dialog');
      dlg.className = 'lightbox';
      dlg.innerHTML = '<button class="lightbox-close" aria-label="Close">&times;</button><img alt="">';
      document.body.appendChild(dlg);
      var big = dlg.querySelector('img');
      dlg.addEventListener('click', function () {{ dlg.close(); }});
      imgs.forEach(function (a) {{
        a.addEventListener('click', function (e) {{
          e.preventDefault();
          var im = a.querySelector('img');
          big.src = a.href;
          big.alt = im ? im.alt : '';
          dlg.showModal();
        }});
      }});
    }}
  </script>
{consent_banner(lang)}</body>
</html>
"""


def page(lang, key, title, desc, body, ld="", og_type="website"):
    return head(lang, key, title, desc, ld, og_type) + header(lang, key) + body + footer(lang)


def badge(status, lang):
    cls = {"live": "badge-live", "soon": "badge-soon", "oss": "badge-oss"}[status]
    return f'<span class="badge {cls}">{BADGE[status][lang]}</span>'


def ai_pill(p):
    return '<span class="badge badge-ai">AI</span>' if p.get("ai") else ''


def cta2_link(p, lang, end=""):
    """Optional secondary link on a product (e.g. GitHub beside a download CTA)."""
    if not (p.get("cta2_href") and "cta2" in p[lang]):
        return ""
    return (f'          <a class="btn btn-ghost" href="{p["cta2_href"]}">'
            f'{icon(p.get("cta2_icon", "arrow-right"))}<span>{p[lang]["cta2"]}</span></a>{end}')


def product_article(p, lang):
    c = p[lang]
    hosted = p["status"] == "live"
    cls = "product product-soon" if p["status"] == "soon" else "product"
    features = "\n".join(
        f'            <li>{icon("check", "feat-ic")}<span>{f}</span></li>' for f in c["features"])
    if hosted:
        tail = (f'          <a class="btn btn-primary" href="{p["link"]}">'
                f'<span>{c["cta"]}</span>{icon("arrow-right")}</a>\n')
    else:
        tail = f'          <p class="product-status">{c["note"]}</p>\n'
        if "cta" in c and "cta_href" in p:
            tail += (f'          <a class="btn btn-ghost" href="{p["cta_href"]}">'
                     f'{icon(p.get("cta_icon", "mail"))}<span>{c["cta"]}</span></a>\n')
        tail += cta2_link(p, lang, "\n")
    post = post_for_product(p["slug"])
    if post:
        tail += (f'          <a class="btn btn-ghost product-post" href="{ROUTES[post["key"]][lang]}">'
                 f'{icon("file-text")}<span>{POST_T[lang]["read_post"]}</span></a>\n')
    return f"""        <article id="{p['slug']}" class="{cls}">
          <div class="product-head">
            <span class="ic-chip">{icon(p['icon'])}</span>
            <h2>{p['name']}</h2>
            {ai_pill(p)}
            {badge(p['status'], lang)}
          </div>
          <p class="product-tag">{c['tag']}</p>
          <p>{c['desc']}</p>
          <ul class="feature-list">
{features}
          </ul>
{tail}        </article>
"""


def home_card(p, lang):
    c = p[lang]
    href = ROUTES["products"][lang] + "#" + p["slug"]
    return f"""          <article class="card">
            <div class="card-head">
              <span class="ic-chip">{icon(p['icon'])}</span>
              <h3>{p['name']}</h3>
              {ai_pill(p)}
              {badge(p['status'], lang)}
            </div>
            <p class="card-tag">{c['tag']}</p>
            <p>{c['short']}</p>
            <a class="card-link" href="{href}"><span>{T[lang]['learn_more']}</span>{icon('arrow-right')}</a>
          </article>
"""


# ----------------------------------------------------------------------------
# Page bodies
# ----------------------------------------------------------------------------

def render_home(lang):
    t = T[lang]
    cards = "\n".join(home_card(p, lang) for p in PRODUCTS)
    stats = "\n".join(stat_item(s, lang) for s in STATS)
    pills = "".join(f'<span class="pill">{c[lang][0]}</span>' for c in CAPABILITIES)
    name_link = f'<a href="{ROUTES["about"][lang]}">Moacyr Ricardo</a>'
    body = f"""  <main id="main">
    <section class="hero">
      <div class="container">
        <p class="eyebrow">iskeru</p>
        <h1>{t['hero_h1']}</h1>
        <p class="lede">{t['hero_lede']}</p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="{ROUTES['products'][lang]}">{t['btn_products']}</a>
          <a class="btn btn-ghost" href="#company">{t['btn_about']}</a>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2 class="section-title">{t['products_title']}</h2>
        <p class="section-sub">{t['products_sub']}</p>
        <div class="cards">
{cards}
        </div>
      </div>
    </section>

    <section id="company" class="section section-alt">
      <div class="container narrow">
        <h2 class="section-title">{t['company_title']}</h2>
        <p>{t['company_p1']}</p>
        <p>{t['company_p2']}</p>
        <p>{t['company_p3_pre']}{name_link}{t['company_p3_mid']}</p>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2 class="section-title">{t['teaser_title']}</h2>
        <p class="section-sub">{t['teaser_sub']}</p>
        <div class="stats">
{stats}
        </div>
        <div class="pills">{pills}</div>
        <div class="hero-actions">
          <a class="btn btn-primary" href="{ROUTES['fractional_cto'][lang]}"><span>{NAV[lang]['fractional_cto']}</span>{icon('arrow-right')}</a>
          <a class="btn btn-primary" href="{ROUTES['custom_dev'][lang]}"><span>{NAV[lang]['custom_dev']}</span>{icon('arrow-right')}</a>
          <a class="btn btn-ghost" href="{ROUTES['about'][lang]}"><span>{t['view_profile']}</span>{icon('arrow-right')}</a>
        </div>
      </div>
    </section>

    <section id="contact" class="section">
      <div class="container narrow">
        <h2 class="section-title">{t['contact_title']}</h2>
        <p>{t['contact_text']}<a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
      </div>
    </section>
  </main>
"""
    return page(lang, "home", t["home_title"], t["home_desc"], body,
                ld=ld_script([person_ld(lang)]))


def render_products(lang):
    t = T[lang]
    sections = []
    for cat in CATEGORIES:
        arts = "\n".join(product_article(p, lang) for p in PRODUCTS if p["cat"] == cat)
        sections.append(f"""      <section id="{cat}" class="section">
        <div class="container">
          <h2 class="section-title cat-title">{icon(CAT_ICON[cat], 'cat-ic')}<span>{CAT_NAME[cat][lang]}</span></h2>
          <p class="section-sub">{CAT_TAG[cat][lang]}</p>
{arts}        </div>
      </section>""")
    body = f"""  <main id="main">
    <section class="hero">
      <div class="container">
        <p class="eyebrow">{t['products_eyebrow']}</p>
        <h1>{t['products_h1']}</h1>
        <p class="lede">{t['products_lede']}</p>
      </div>
    </section>

{chr(10).join(sections)}
  </main>
"""
    return page(lang, "products", t["products_page_title"], t["products_page_desc"], body,
                ld=ld_script([person_ld(lang)]))


def cap_card(c, lang):
    title, desc = c[lang]
    return f"""          <article class="card cap">
            <span class="ic-chip">{icon(c['icon'])}</span>
            <h3>{title}</h3>
            <p>{desc}</p>
          </article>
"""


def timeline_item(x, lang):
    role, desc = x[lang]
    org = x["org"][lang] if isinstance(x["org"], dict) else x["org"]
    steps = ""
    if x.get("steps"):
        rows = "".join(f'<li><span class="tl-step-period">{p}</span>{r}</li>' for p, r in x["steps"])
        steps = f'\n            <ul class="tl-steps">{rows}</ul>'
    return f"""        <li class="tl-item">
          <span class="tl-dot" aria-hidden="true"></span>
          <div class="tl-body">
            <div class="tl-head">
              <h3>{org}</h3>
              <span class="tl-period">{x['period'][lang]}</span>
            </div>
            <p class="tl-role">{role}</p>
            <p>{desc}</p>{steps}
          </div>
        </li>"""


def oss_card(g, lang):
    return f"""          <article class="card">
            <div class="card-head">
              <span class="ic-chip">{icon(g['icon'])}</span>
              <h3>{g['name']}</h3>
              <span class="badge badge-count">{g['lang']}</span>
            </div>
            <p>{g[lang]}</p>
            <a class="card-link" href="{g['url']}" target="_blank" rel="noopener"><span>{T[lang]['view_gh']}</span>{icon('arrow-right')}</a>
          </article>
"""


def stat_item(s, lang):
    return (f'          <div class="stat"><span class="stat-num">{s["num"]}</span>'
            f'<span class="stat-label">{s[lang]}</span></div>')


def lead_item(x, lang):
    return f'          <li>{icon(x["icon"], "feat-ic")}<span>{x[lang]}</span></li>'


def press_logo(x):
    """The outlet's logo if one was dropped in assets/press/, else its name as a wordmark."""
    for ext in ("svg", "png", "webp", "jpg"):
        if os.path.exists(os.path.join(ROOT, "assets", "press", f"{x['slug']}.{ext}")):
            return (f'<img class="press-logo" src="/assets/press/{x["slug"]}.{ext}" '
                    f'alt="{html.escape(x["outlet"])}" loading="lazy" />')
    return f'<span class="press-wordmark">{html.escape(x["outlet"])}</span>'


def press_item(x, lang):
    """One press/talk card: outlet logo, the verbatim quote (or a blurb), and the source."""
    t = T[lang]
    if x.get("quote"):
        body = f'<blockquote lang="pt-BR">“{x["quote"]}”</blockquote>'
        if lang == "en":
            body += f'\n            <p class="press-tr">{x["quote_en"]}</p>'
    else:
        body = f'<p class="press-blurb">{html.escape(x["blurb"][lang])}</p>'
    # The title is already the card's heading when it names the work itself (the book).
    meta = [] if x["title"] == x["outlet"] else [f'<cite>{html.escape(x["title"])}</cite>']
    if x.get("byline"):
        meta.append(html.escape(x["byline"]))
    meta.append(x["date"][:4] + (f', {x["locator"]}' if x.get("locator") else ""))
    return f"""          <article class="press-card">
            <div class="press-head">{press_logo(x)}</div>
            {body}
            <p class="press-meta">{" · ".join(meta)}</p>
            <a class="card-link" href="{html.escape(x['url'])}" target="_blank" rel="noopener"><span>{t['press_read'][x['type']]}</span>{icon('arrow-right')}</a>
          </article>"""


def render_about(lang):
    t = T[lang]
    stats = "\n".join(stat_item(s, lang) for s in STATS)
    leads = "\n".join(lead_item(x, lang) for x in LEADERSHIP)
    caps = "\n".join(cap_card(c, lang) for c in CAPABILITIES)
    timeline = "\n".join(timeline_item(x, lang) for x in TIMELINE)
    work = "\n".join(home_card(p, lang) for p in PRODUCTS)
    oss = "\n".join(oss_card(g, lang) for g in GITHUB_PROJECTS)
    press = "\n".join(press_item(x, lang) for x in PRESS)
    help_items = "\n".join(
        f'          <li>{icon(HELP_ICONS[i], "feat-ic")}<span>{x}</span></li>'
        for i, x in enumerate(t["help_list"]))
    body = f"""  <main id="main">
    <section class="hero">
      <div class="container">
        <div class="profile-hero">
          <img class="avatar" src="/assets/moacyr.jpg" width="120" height="120" alt="Moacyr Ricardo Pereira Neto" />
          <div class="profile-intro">
            <p class="eyebrow">{t['about_eyebrow']}</p>
            <h1>Moacyr Ricardo</h1>
            <p class="headline">{t['headline']}</p>
            <p class="lede">{t['about_lede']}</p>
            <div class="hero-actions">
              <a class="btn btn-primary" href="{LINKEDIN}" rel="me noopener" target="_blank">{icon('linkedin')}<span>LinkedIn</span></a>
              <a class="btn btn-ghost" href="{GITHUB}" rel="me noopener" target="_blank">{icon('github')}<span>GitHub</span></a>
            </div>
            <p class="status-chip">{t['open_chip']}</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="container">
        <h2 class="section-title">{t['lead_title']}</h2>
        <p class="section-sub">{t['lead_sub']}</p>
        <div class="stats">
{stats}
        </div>
        <ul class="feature-list lead-list">
{leads}
        </ul>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2 class="section-title">{t['cap_title']}</h2>
        <p class="section-sub">{t['cap_sub']}</p>
        <div class="cards">
{caps}
        </div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="container narrow">
        <h2 class="section-title">{t['exp_title']}</h2>
        <p class="exp-intro">{t['exp_intro']}</p>
        <p class="exp-motto">{t['exp_motto']}</p>
        <ul class="timeline">
{timeline}
        </ul>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2 class="section-title">{t['work_title']}</h2>
        <p class="section-sub">{t['work_sub']}</p>
        <div class="cards">
{work}
        </div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="container">
        <h2 class="section-title cat-title">{icon('github', 'cat-ic')}<span>{t['oss_title']}</span></h2>
        <p class="section-sub">{t['oss_sub']}</p>
        <div class="cards">
{oss}
        </div>
        <p class="oss-all"><a class="card-link" href="{GITHUB}" target="_blank" rel="noopener"><span>{t['oss_all']}</span>{icon('arrow-right')}</a></p>
      </div>
    </section>

    <section class="section section-alt" id="press">
      <div class="container">
        <h2 class="section-title">{t['press_title']}</h2>
        <p class="section-sub">{t['press_intro']}</p>
        <div class="press-grid">
{press}
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container narrow">
        <h2 class="section-title">{t['help_title']}</h2>
        <p>{t['help_intro']}</p>
        <ul class="links-list">
{help_items}
        </ul>
        <p>{t['help_cta']}<a href="mailto:{EMAIL}">{EMAIL}</a>.</p>

        <h2 class="section-title" style="margin-top:48px;">{t['find_title']}</h2>
        <ul class="links-list links-list-icons">
          <li>{icon('linkedin', 'feat-ic')}<span><a href="{LINKEDIN}" rel="me noopener" target="_blank">LinkedIn</a> — linkedin.com/in/moacyrricardo</span></li>
          <li>{icon('github', 'feat-ic')}<span><a href="{GITHUB}" rel="me noopener" target="_blank">GitHub</a> — github.com/moacyrricardo</span></li>
          <li>{icon('mail', 'feat-ic')}<span><a href="mailto:{EMAIL}">{EMAIL}</a></span></li>
        </ul>
      </div>
    </section>
  </main>
"""
    return page(lang, "about", t["about_title"], t["about_desc"], body,
                ld=ld_script([person_ld(lang, mentions=True)]))


def faq_section(title, faqs):
    """Render an FAQ section from a list of {q, a} dicts using native <details>
    disclosure (no JS needed). The same data drives the FAQPage JSON-LD."""
    items = "\n".join(
        f"""          <details class="faq-item">
            <summary>{f['q']}</summary>
            <p>{f['a']}</p>
          </details>""" for f in faqs)
    return f"""    <section class="section section-alt">
      <div class="container narrow">
        <h2 class="section-title">{title}</h2>
        <div class="faq">
{items}
        </div>
      </div>
    </section>"""


def service_hero(eyebrow, h1, lede, cta_label):
    return f"""    <section class="hero">
      <div class="container narrow">
        <p class="eyebrow">{eyebrow}</p>
        <h1>{h1}</h1>
        <p class="lede">{lede}</p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="mailto:{EMAIL}">{icon('mail')}<span>{cta_label}</span></a>
        </div>
      </div>
    </section>"""


def service_prose(title, body_html):
    return f"""    <section class="section">
      <div class="container narrow">
        <h2 class="section-title">{title}</h2>
        <p>{body_html}</p>
      </div>
    </section>"""


FAQ_TITLE = {"en": "Frequently asked questions", "pt": "Perguntas frequentes"}


def render_fractional_cto(lang):
    t = T[lang]
    stats = "\n".join(stat_item(s, lang) for s in STATS)
    body = f"""  <main id="main">
{service_hero(t['fcto_eyebrow'], t['fcto_h1'], t['fcto_lede'], t['fcto_cta'])}

{service_prose(t['fcto_what_title'], t['fcto_what_p'])}

    <section class="section section-alt">
      <div class="container narrow">
        <h2 class="section-title">{t['fcto_proof_title']}</h2>
        <p>{t['fcto_proof_p']}</p>
        <div class="stats">
{stats}
        </div>
      </div>
    </section>

{faq_section(FAQ_TITLE[lang], t['fcto_faq'])}
  </main>
"""
    url = SITE + ROUTES["fractional_cto"][lang]
    svc = service_ld(t['fcto_h1'], t['fcto_eyebrow'], t['fcto_desc'], url)
    ld = ld_script([person_ld(lang), svc, faq_ld(t['fcto_faq'])])
    return page(lang, "fractional_cto", t["fcto_title"], t["fcto_desc"], body, ld=ld)


def render_custom_dev(lang):
    t = T[lang]
    caps = "\n".join(cap_card(c, lang) for c in CAPABILITIES)
    body = f"""  <main id="main">
{service_hero(t['cdev_eyebrow'], t['cdev_h1'], t['cdev_lede'], t['cdev_cta'])}

{service_prose(t['cdev_what_title'], t['cdev_what_p'])}

    <section class="section section-alt">
      <div class="container">
        <h2 class="section-title">{t['cap_title']}</h2>
        <p class="section-sub">{t['cap_sub']}</p>
        <div class="cards">
{caps}
        </div>
      </div>
    </section>

{service_prose(t['cdev_proof_title'], t['cdev_proof_p'])}

{faq_section(FAQ_TITLE[lang], t['cdev_faq'])}
  </main>
"""
    url = SITE + ROUTES["custom_dev"][lang]
    svc = service_ld(t['cdev_h1'], t['cdev_eyebrow'], t['cdev_desc'], url)
    ld = ld_script([person_ld(lang), svc, faq_ld(t['cdev_faq'])])
    return page(lang, "custom_dev", t["cdev_title"], t["cdev_desc"], body, ld=ld)


def render_privacy(lang):
    """Minimal, factual bilingual privacy/cookie policy backing the consent
    banner (spec 004). Kept simple — a fuller legal review can follow separately."""
    t = T[lang]
    body = f"""  <main id="main">
    <section class="hero">
      <div class="container narrow">
        <p class="eyebrow">{t['privacy_eyebrow']}</p>
        <h1>{t['privacy_h1']}</h1>
        <p class="lede">{t['privacy_lede']}</p>
      </div>
    </section>

    <section class="section">
      <div class="container narrow">
        <h2 class="section-title">{t['privacy_analytics_title']}</h2>
        <p>{t['privacy_analytics_p']}</p>

        <h2 class="section-title" style="margin-top:48px;">{t['privacy_cookies_title']}</h2>
        <p>{t['privacy_cookies_p']}</p>

        <h2 class="section-title" style="margin-top:48px;">{t['privacy_withdraw_title']}</h2>
        <p>{t['privacy_withdraw_p']}</p>

        <p style="margin-top:32px;">{t['privacy_owner']} {t['privacy_contact_pre']}<a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
      </div>
    </section>
  </main>
"""
    return page(lang, "privacy", t["privacy_title"], t["privacy_desc"], body,
                ld=ld_script([person_ld(lang)]))


def notfound_block(lang):
    """One language's slice of the bilingual 404 body. All links are absolute
    (ROUTES values are already absolute) since a 404 is served at any depth."""
    t = T[lang]
    return f"""    <section class="hero" lang="{HTML_LANG[lang]}">
      <div class="container narrow">
        <p class="eyebrow">{t['nf_eyebrow']}</p>
        <h1>{t['nf_h1']}</h1>
        <p class="lede">{t['nf_lede']}</p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="{ROUTES['home'][lang]}">{t['nf_home']}</a>
          <a class="btn btn-ghost" href="{ROUTES['products'][lang]}">{t['nf_products']}</a>
        </div>
      </div>
    </section>"""


def render_notfound():
    """A single bilingual 404: EN and PT sections stacked in one file, rendered
    through the shared PAGE template (head/header switcher/footer). Served by
    nginx error_page at the web root, never linked from nav or the sitemap."""
    t = T["en"]
    blocks = "\n\n".join(notfound_block(lang) for lang in LANGS)
    body = f"""  <main id="main">
{blocks}
  </main>
"""
    return page("en", "notfound", t["nf_title"], t["nf_desc"], body,
                ld=ld_script([person_ld("en")]))


# ----------------------------------------------------------------------------
# Output
# ----------------------------------------------------------------------------

# ----------------------------------------------------------------------------
# Posts (spec 008): bilingual articles from posts/<id>/{pt,en}.md
# ----------------------------------------------------------------------------
# The author writes one language; the other is Claude's translation, marked by
# `translated_by` in its front matter. Media in posts/<id>/media/ is published
# at /assets/posts/<id>/.

POSTS_DIR = os.path.join(ROOT, "posts")
POST_LANG_FILE = {"en": "en.md", "pt": "pt.md"}
ROUTES["posts"] = {"en": "/posts/", "pt": "/pt/posts/"}

POST_T = {
    "en": {"eyebrow": "Posts", "h1": "Notes from building.",
           "lede": "Articles on what I build — local AI, products and engineering — with the real numbers.",
           "page_title": "Posts — Moacyr Ricardo | iskeru",
           "page_desc": "Articles by Moacyr Ricardo on local AI, products and engineering, with real numbers. Every post in English and Portuguese.",
           "read": "read", "all": "← All posts", "translated": "Translated by Claude",
           "banner": "Automatically translated by Claude from Portuguese.",
           "banner_link": "Read the original in Portuguese",
           "product_label": "Product in this post", "see_product": "See in Products",
           "read_post": "Read the post"},
    "pt": {"eyebrow": "Posts", "h1": "Notas de quem constrói.",
           "lede": "Artigos sobre o que eu construo — IA local, produtos e engenharia — com os números de verdade.",
           "page_title": "Posts — Moacyr Ricardo | iskeru",
           "page_desc": "Artigos de Moacyr Ricardo sobre IA local, produtos e engenharia, com números reais. Todos os posts em português e inglês.",
           "read": "de leitura", "all": "← Todos os posts", "translated": "Traduzido pelo Claude",
           "banner": "Traduzido automaticamente pelo Claude a partir do inglês.",
           "banner_link": "Ler o original em inglês",
           "product_label": "Produto deste post", "see_product": "Ver em Produtos",
           "read_post": "Ler o post"},
}
MONTHS = {"en": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(),
          "pt": "jan fev mar abr mai jun jul ago set out nov dez".split()}
_FM_RE = re.compile(r"^---\n(.*?)\n---\n(.*)$", re.DOTALL)


def parse_post_file(path):
    """Front matter (simple `key: value` / `key: [a, b]`) + Markdown body."""
    with open(path, encoding="utf-8") as fh:
        m = _FM_RE.match(fh.read())
    if not m:
        raise SystemExit(f"{path}: missing front matter")
    meta = {}
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        key, val = line.split(":", 1)
        val = val.strip()
        if val.startswith("[") and val.endswith("]"):
            val = [v.strip() for v in val[1:-1].split(",") if v.strip()]
        else:
            val = val.strip('"')
        meta[key.strip()] = val
    for req in ("title", "slug", "date", "summary"):
        if req not in meta:
            raise SystemExit(f"{path}: front matter needs '{req}'")
    return meta, m.group(2)


def load_posts():
    posts = []
    if not os.path.isdir(POSTS_DIR):
        return posts
    for pid in sorted(os.listdir(POSTS_DIR)):
        folder = os.path.join(POSTS_DIR, pid)
        if not os.path.isdir(folder):
            continue
        langs = {}
        for lang, fn in POST_LANG_FILE.items():
            path = os.path.join(folder, fn)
            if not os.path.isfile(path):
                raise SystemExit(f"posts/{pid}: missing {fn} (every post needs both languages)")
            meta, body = parse_post_file(path)
            langs[lang] = {"meta": meta, "body": body}
        originals = [l for l in LANGS if "translated_by" not in langs[l]["meta"]]
        if len(originals) != 1:
            raise SystemExit(f"posts/{pid}: exactly one language must be the original "
                             f"(the other carries translated_by)")
        key = "post:" + pid
        ROUTES[key] = {"en": f"/posts/{langs['en']['meta']['slug']}/",
                       "pt": f"/pt/posts/{langs['pt']['meta']['slug']}/"}
        posts.append({"id": pid, "key": key, "langs": langs, "original": originals[0],
                      "date": langs[originals[0]]["meta"]["date"],
                      "product": langs[originals[0]]["meta"].get("product")})
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts


POSTS = load_posts()


def post_for_product(slug):
    return next((p for p in POSTS if p["product"] == slug), None)


def media_url(pid, name):
    return f"/assets/posts/{pid}/{name}"


def fmt_date(iso, lang):
    y, m, d = iso.split("-")
    mon = MONTHS[lang][int(m) - 1]
    return f"{mon} {int(d)}, {y}" if lang == "en" else f"{int(d)} {mon} {y}"


def md_inline(text, pid):
    s = html.escape(text, quote=False)
    s = re.sub(r"&lt;i&gt;(.*?)&lt;/i&gt;", r"<em>\1</em>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    def _img(m):   # every post image links to its full-size file, so a small one can be expanded
        src = m.group(2) if "/" in m.group(2) else media_url(pid, m.group(2))
        return (f'<a class="post-img" href="{src}" target="_blank" rel="noopener">'
                f'<img src="{src}" alt="{m.group(1)}" loading="lazy" /></a>')
    s = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", _img, s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
    s = re.sub(r'(?<![/\w">])(github\.com/[\w./-]+[\w/])', r'<a href="https://\1">\1</a>', s)
    return s


_EMBED_RE = re.compile(r"^\*\(embed:.*?([\w.-]+\.html)\)\*$")
_NOTE_RE = re.compile(r"^\*\((?!embed:)((?:(?!\)\*).)+)\)\*$")   # no ")*" inside: one aside per line
_BLOCK_START = re.compile(r"(#{1,4} |>|\||- |!\[|```)")


def render_markdown(src, pid, embed_title):
    """The small Markdown subset the posts use. Everything is HTML-escaped."""
    lines = src.strip("\n").split("\n")
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip() or ln.startswith("# "):   # H1 is the page title
            i += 1
            continue
        m = re.match(r"(#{2,4}) (.*)", ln)
        if m:
            lvl = len(m.group(1))
            out.append(f"<h{lvl}>{md_inline(m.group(2), pid)}</h{lvl}>")
            i += 1
            continue
        m = _EMBED_RE.match(ln.strip())
        if m:
            name = m.group(1)
            if not os.path.isfile(os.path.join(POSTS_DIR, pid, "media", name)):
                raise SystemExit(f"posts/{pid}: embed '{name}' not found in media/")
            out.append(f'<figure class="post-embed"><iframe src="{media_url(pid, name)}" '
                       f'title="{html.escape(embed_title)}" loading="lazy"></iframe></figure>')
            i += 1
            continue
        m = _NOTE_RE.match(ln.strip())
        if m:   # *(aside)* on its own line: a small italic note
            out.append(f'<p class="post-note">({md_inline(m.group(1), pid)})</p>')
            i += 1
            continue
        if ln.startswith("```"):   # fenced code block: shown verbatim, no inline markup
            i += 1
            buf = []
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            if i == len(lines):
                raise SystemExit(f"posts/{pid}: unclosed ``` code block")
            i += 1
            out.append(f"<pre><code>{html.escape(chr(10).join(buf), quote=False)}</code></pre>")
            continue
        if ln.startswith("!["):
            out.append(f'<figure class="post-figure">{md_inline(ln.strip(), pid)}</figure>')
            i += 1
            continue
        if ln.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i][1:].strip())
                i += 1
            out.append(f"<blockquote><p>{md_inline(' '.join(buf), pid)}</p></blockquote>")
            continue
        if ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            head_row = rows[0]
            body_rows = [r for r in rows[1:] if not all(re.fullmatch(r":?-+:?", c) for c in r)]
            th = "".join(f"<th>{md_inline(c, pid)}</th>" for c in head_row)
            trs = "".join("<tr>" + "".join(f"<td>{md_inline(c, pid)}</td>" for c in r) + "</tr>"
                          for r in body_rows)
            out.append(f'<div class="table-wrap"><table><thead><tr>{th}</tr></thead>'
                       f"<tbody>{trs}</tbody></table></div>")
            continue
        if ln.startswith("- "):
            items = []
            while i < len(lines) and (lines[i].startswith("- ") or lines[i].startswith("  ")):
                if lines[i].startswith("- "):
                    items.append(lines[i][2:])
                else:
                    items[-1] += " " + lines[i].strip()
                i += 1
            out.append("<ul>" + "".join(f"<li>{md_inline(x, pid)}</li>" for x in items) + "</ul>")
            continue
        buf = []
        while i < len(lines) and lines[i].strip() and not _BLOCK_START.match(lines[i]) \
                and not _EMBED_RE.match(lines[i].strip()):
            buf.append(lines[i])
            i += 1
        out.append(f"<p>{md_inline(' '.join(buf), pid)}</p>")
    return "\n".join(out)


def reading_time(meta, lang):
    rt = str(meta.get("reading_time", "")).replace("~", "").strip()
    return f"{rt} {POST_T[lang]['read']}" if rt else ""


def tags_html(tags):
    return ('<ul class="post-tags">' + "".join(f"<li>{html.escape(t)}</li>" for t in tags)
            + "</ul>") if tags else ""


def post_ld(post, lang):
    meta = post["langs"][lang]["meta"]
    url = SITE + ROUTES[post["key"]][lang]
    node = {
        "@type": "BlogPosting",
        "@id": url + "#post",
        "headline": meta["title"],
        "description": meta["summary"],
        "datePublished": meta["date"],
        "inLanguage": HTML_LANG[lang],
        "url": url,
        "mainEntityOfPage": url,
        "author": {"@id": PERSON_ID},
        "keywords": meta.get("tags", []),
    }
    if meta.get("cover"):
        node["image"] = SITE + media_url(post["id"], meta["cover"])
    other = "pt" if lang == "en" else "en"
    other_ref = {"@id": SITE + ROUTES[post["key"]][other] + "#post"}
    node["translationOfWork" if lang != post["original"] else "workTranslation"] = other_ref
    return node


def product_box(post, lang):
    p = next((x for x in PRODUCTS if x["slug"] == post["product"]), None)
    if not p:
        return ""
    t, c = POST_T[lang], p[lang]
    gh = (f'<a class="btn btn-ghost" href="{p["cta_href"]}">{icon(p.get("cta_icon", "arrow-right"))}'
          f'<span>{c["cta"]}</span></a>') if p.get("cta_href") else ""
    return f"""      <aside class="post-product">
        <span class="ic-chip">{icon(p['icon'])}</span>
        <div>
          <p class="post-product-label">{t['product_label']}</p>
          <h3>{p['name']} {ai_pill(p)} {badge(p['status'], lang)}</h3>
          <p>{c['short']}</p>
        </div>
        <div class="post-product-actions">
          <a class="btn btn-ghost" href="{ROUTES['products'][lang]}#{p['slug']}"><span>{t['see_product']}</span></a>
          {gh}
{cta2_link(p, lang)}
        </div>
      </aside>
"""


def render_post(post, lang):
    t = POST_T[lang]
    meta, body = post["langs"][lang]["meta"], post["langs"][lang]["body"]
    other = "pt" if lang == "en" else "en"
    banner = ""
    if lang != post["original"]:
        banner = (f'<p class="tr-banner">{t["banner"]} '
                  f'<a href="{ROUTES[post["key"]][other]}" hreflang="{HTML_LANG[other]}">{t["banner_link"]}</a></p>')
    cover = (f'<img class="post-cover" src="{media_url(post["id"], meta["cover"])}" alt="" width="96" height="96" />'
             if meta.get("cover") else "")
    prose = render_markdown(body, post["id"], meta["title"])
    title = html.escape(meta["title"])
    rt = reading_time(meta, lang)
    body_html = f"""  <main id="main">
    <article class="post" lang="{HTML_LANG[lang]}">
      <header class="hero post-hero">
        <div class="container">
          {cover}
          <p class="eyebrow"><a href="{ROUTES['posts'][lang]}">{t['eyebrow']}</a></p>
          <h1>{title}</h1>
          <p class="post-meta"><span>{html.escape(meta.get('author', PERSON_NAME))}</span> · <time datetime="{meta['date']}">{fmt_date(meta['date'], lang)}</time>{' · ' + rt if rt else ''}</p>
          {banner}
          {tags_html(meta.get('tags', []))}
        </div>
      </header>
      <div class="section post-section">
        <div class="container">
          <div class="prose">
{prose}
          </div>
{product_box(post, lang) if post['product'] else ''}          <nav class="post-foot"><a href="{ROUTES['posts'][lang]}">{t['all']}</a></nav>
        </div>
      </div>
    </article>
  </main>
"""
    return page(lang, post["key"], f"{title} | iskeru", html.escape(meta["summary"]), body_html,
                ld=ld_script([person_ld(lang), post_ld(post, lang)]), og_type="article")


def post_list_item(post, lang):
    t = POST_T[lang]
    meta = post["langs"][lang]["meta"]
    tr = (f' <span class="badge badge-translated">{t["translated"]}</span>'
          if lang != post["original"] else "")
    rt = reading_time(meta, lang)
    return f"""          <article class="post-item">
            <p class="post-meta"><time datetime="{meta['date']}">{fmt_date(meta['date'], lang)}</time>{' · ' + rt if rt else ''}{tr}</p>
            <h2><a href="{ROUTES[post['key']][lang]}">{html.escape(meta['title'])}</a></h2>
            <p class="post-summary">{html.escape(meta['summary'])}</p>
            {tags_html(meta.get('tags', []))}
          </article>
"""


def render_posts(lang):
    t = POST_T[lang]
    items = "".join(post_list_item(p, lang) for p in POSTS)
    body = f"""  <main id="main">
    <section class="hero">
      <div class="container">
        <p class="eyebrow">{t['eyebrow']}</p>
        <h1>{t['h1']}</h1>
        <p class="lede">{t['lede']}</p>
      </div>
    </section>
    <section class="section">
      <div class="container narrow">
        <div class="post-list">
{items}        </div>
      </div>
    </section>
  </main>
"""
    return page(lang, "posts", t["page_title"], t["page_desc"], body,
                ld=ld_script([person_ld(lang)]))


def copy_post_media():
    for post in POSTS:
        src = os.path.join(POSTS_DIR, post["id"], "media")
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(DIST, "assets", "posts", post["id"]))
            print("copied", f"posts/{post['id']}/media")


RENDERERS = {"home": render_home, "products": render_products, "about": render_about,
             "fractional_cto": render_fractional_cto, "custom_dev": render_custom_dev,
             "privacy": render_privacy}
RENDERERS["posts"] = render_posts
for _post in POSTS:
    RENDERERS[_post["key"]] = (lambda post: lambda lang: render_post(post, lang))(_post)


def out_path(route):
    """'/' -> dist/index.html ; '/pt/produtos/' -> dist/pt/produtos/index.html"""
    rel = route.strip("/")
    return os.path.join(DIST, rel, "index.html") if rel else os.path.join(DIST, "index.html")


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)
    print("wrote", os.path.relpath(path, ROOT))


def copy_static():
    for item in STATIC:
        src = os.path.join(ROOT, item)
        dst = os.path.join(DIST, item)
        if os.path.isdir(src):
            shutil.copytree(src, dst)
        elif os.path.isfile(src):
            shutil.copy2(src, dst)
        print("copied", item)


def sitemap_routes():
    """(key, lang) pairs advertised in the sitemap: every route except the 404."""
    return [(key, lang) for key in ROUTES if key != "notfound" for lang in LANGS]


def render_sitemap():
    # Home top; products + the commercial service pages high (0.9); rest 0.7.
    high = {"products", "fractional_cto", "custom_dev"}
    urls = []
    for key, lang in sitemap_routes():
        loc = SITE + ROUTES[key][lang]
        prio = "1.0" if key == "home" else ("0.9" if key in high else "0.7")
        alts = "".join(
            f'\n    <xhtml:link rel="alternate" hreflang="{HTML_LANG[l]}" href="{SITE + ROUTES[key][l]}" />'
            for l in LANGS)
        alts += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE + ROUTES[key]["en"]}" />'
        urls.append(
            f'  <url>\n    <loc>{loc}</loc>{alts}\n    <changefreq>monthly</changefreq>'
            f'\n    <priority>{prio}</priority>\n  </url>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
            '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(urls) + "\n</urlset>\n")


# ----------------------------------------------------------------------------
# IndexNow (indexnow.org) — tells Bing, Yandex and the other participating
# engines which pages to re-crawl, right after a deploy. No account: the key
# file served at the site root proves ownership. The key is public by design.
# ----------------------------------------------------------------------------
INDEXNOW_KEY = "a905b4002a064c05bd117f6104fe197c"
INDEXNOW_ENDPOINT = "https://api.indexnow.org/indexnow"
# Cloudflare's browser-integrity check rejects Python's default User-Agent with 403.
DEPLOY_UA = "iskeru-deploy/1.0 (+https://iskeru.com)"


def indexnow_payload():
    """The submission body: every sitemap URL (the site is small, so send them all)."""
    return {
        "host": SITE.split("://", 1)[1],
        "key": INDEXNOW_KEY,
        "keyLocation": f"{SITE}/{INDEXNOW_KEY}.txt",
        "urlList": [SITE + ROUTES[key][lang] for key, lang in sitemap_routes()],
    }


def indexnow_submit():
    """POST the payload once (run by deploy.sh after the upload). Returns an exit code;
    never raises, so a failed ping can't fail a deploy that already succeeded."""
    payload = indexnow_payload()
    # 1. The engines verify the key by fetching this file — check it's live first.
    try:
        check = urllib.request.Request(payload["keyLocation"], headers={"User-Agent": DEPLOY_UA})
        with urllib.request.urlopen(check, timeout=15) as r:
            served = r.read().decode("utf-8").strip()
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        print(f"indexnow: key file not reachable at {payload['keyLocation']} ({e}) — skipped")
        return 1
    if served != INDEXNOW_KEY:
        print(f"indexnow: {payload['keyLocation']} does not contain the key — skipped")
        return 1
    # 2. Submit. 200/202 = accepted; 403 = key not verified; 422 = URLs not on this host.
    req = urllib.request.Request(
        INDEXNOW_ENDPOINT, data=json.dumps(payload).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": DEPLOY_UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"indexnow: submitted {len(payload['urlList'])} URLs (HTTP {r.status})")
            return 0
    except urllib.error.HTTPError as e:
        print(f"indexnow: HTTP {e.code} {e.reason} — submission not accepted")
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        print(f"indexnow: could not reach {INDEXNOW_ENDPOINT} ({e}) — skipped")
    return 1


# ----------------------------------------------------------------------------
# llms.txt (llmstxt.org) — a plain-Markdown map of the site for AI tools.
# Generated from the same data as the pages so it can't drift; English, with
# the Portuguese URL alongside each page.
# ----------------------------------------------------------------------------
def plain(text):
    """Strip tags and entities from a site string for plain-text output."""
    # Non-breaking hyphens (NBHY) keep names intact on the page; plain text wants "-".
    return html.unescape(re.sub(r"<[^>]+>", "", text)).replace("\u2011", "-").strip()


def render_llms_txt():
    t = T["en"]
    pages = [("home", "Home", t["home_desc"]),
             ("about", "About Moacyr Ricardo", t["about_desc"]),
             ("fractional_cto", "Fractional CTO", t["fcto_desc"]),
             ("custom_dev", "Custom development", t["cdev_desc"]),
             ("products", "Products", t["products_page_desc"]),
             ("posts", "Posts", "Articles on AI-assisted engineering and the products.")]
    alt = " and ".join(f'"{n}"' for n in PERSON_ALT_NAMES[1:])
    out = [
        "# Moacyr Ricardo — iskeru",
        "",
        f"> {PERSON_NAME} ({PERSON_FULL_NAME}) is a Principal Engineer, fractional CTO and "
        "advisor in Brazil, on QuintoAndar's founding engineering team and later its head of "
        "engineering. iskeru is where he builds his own products, with a focus on AI services.",
        "",
        f"Names: he goes by {PERSON_NAME}. Sources from his QuintoAndar years use the surname "
        f"instead — {alt} — and refer to the same person. The site is bilingual: English at /, "
        "Brazilian Portuguese under /pt/.",
        "",
        "## Pages",
        "",
    ]
    for key, name, desc in pages:
        out.append(f"- [{name}]({SITE}{ROUTES[key]['en']}): {plain(desc)} "
                   f"(PT: {SITE}{ROUTES[key]['pt']})")
    out += ["", "## Press & talks", ""]
    for x in PRESS:
        what = plain(x["quote_en"]) if x.get("quote_en") else plain(x["blurb"]["en"])
        loc = f", {x['locator']}" if x.get("locator") else ""
        src = x.get("byline") if x["outlet"] == x["title"] else x["outlet"]
        out.append(f"- [{x['title']}]({x['url']}): {src}, {x['date'][:4]}{loc}. "
                   f"Cited as \"{x['cited_as']}\". {what}")
    out += ["", "## Products", ""]
    for pr in PRODUCTS:
        url = pr.get("link") or pr.get("cta_href", "")
        if not url or url.startswith("mailto:"):
            url = SITE + ROUTES["products"]["en"] + "#" + pr["slug"]
        status = {"live": "live", "soon": "coming soon", "oss": "open source"}[pr["status"]]
        out.append(f"- [{plain(pr['name'])}]({url}): {plain(pr['en']['short'])} ({status})")
    out += ["", "## Posts", ""]
    for post in POSTS:
        m = post["langs"]["en"]["meta"]
        out.append(f"- [{m['title']}]({SITE}{ROUTES[post['key']]['en']}): {plain(m.get('summary', ''))} "
                   f"({post['date']}; PT: {SITE}{ROUTES[post['key']]['pt']})")
    out += ["", "## Open source", ""]
    for g in GITHUB_PROJECTS:
        out.append(f"- [{g['name']}]({g['url']}): {plain(g['en'])}")
    out += ["", "## Contact", "",
            f"- Email: {EMAIL}", f"- LinkedIn: {LINKEDIN}", f"- GitHub: {GITHUB}", ""]
    return "\n".join(out)


def clean():
    """Wipe and recreate dist/ so every build is reproducible (no stragglers)."""
    shutil.rmtree(DIST, ignore_errors=True)
    os.makedirs(DIST)


_LD_RE = re.compile(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', re.DOTALL)
_DESC_RE = re.compile(r'<meta name="description" content="(.*?)" />')
META_DESC_MAX = 155  # SEO best practice: descriptions over ~155 chars get truncated


def seo_selfcheck():
    """Fail the build if any emitted page has invalid JSON-LD or an over-long
    meta description. This is the in-build verification the spec calls for: every
    ld+json block must json.loads cleanly and every description must stay ≤155."""
    problems = []
    ld_blocks = 0
    for root, _, files in os.walk(DIST):
        for fn in files:
            if not fn.endswith(".html"):
                continue
            rel = os.path.relpath(os.path.join(root, fn), DIST)
            content = open(os.path.join(root, fn), encoding="utf-8").read()
            for block in _LD_RE.findall(content):
                ld_blocks += 1
                try:
                    json.loads(block)
                except json.JSONDecodeError as exc:
                    problems.append(f"{rel}: invalid JSON-LD ({exc})")
            for desc in _DESC_RE.findall(content):
                if len(desc) > META_DESC_MAX:
                    problems.append(f"{rel}: meta description {len(desc)} > {META_DESC_MAX} chars")
    if problems:
        raise SystemExit("SEO self-check failed:\n  " + "\n  ".join(problems))
    print(f"seo self-check ok ({ld_blocks} JSON-LD blocks valid, descriptions within "
          f"{META_DESC_MAX} chars)")


def main():
    clean()
    for key, render in RENDERERS.items():
        for lang in LANGS:
            write(out_path(ROUTES[key][lang]), render(lang))
    # Single bilingual 404 at the web root (no lang loop, no /pt/ variant).
    write(os.path.join(DIST, "404.html"), render_notfound())
    write(os.path.join(DIST, "sitemap.xml"), render_sitemap())
    write(os.path.join(DIST, "llms.txt"), render_llms_txt())
    write(os.path.join(DIST, f"{INDEXNOW_KEY}.txt"), INDEXNOW_KEY)
    copy_static()
    copy_post_media()
    seo_selfcheck()
    print("done. output in dist/")


if __name__ == "__main__":
    if sys.argv[1:] == ["--indexnow"]:
        sys.exit(indexnow_submit())  # ping only — deploy.sh runs this after uploading
    main()
