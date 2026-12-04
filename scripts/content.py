"""Conteúdo editorial do site, organizado por rota."""

NOTICE = "Trabalhamos exclusivamente sob encomenda. Não temos produtos à pronta entrega."
INTRO = "Bolos personalizados, brigadeiros, beijinhos e doces preparados artesanalmente com ingredientes selecionados de qualidade premium, para tornar sua comemoração ainda mais especial."
ABOUT = "A Dona Vilma Bolos é uma confeitaria artesanal de Caieiras, São Paulo. Preparamos bolos e doces com ingredientes selecionados de qualidade premium, valorizando o sabor, o cuidado no preparo e os detalhes de cada encomenda."
ABOUT_MORE = "Acreditamos que um bolo faz parte da história de uma celebração. Por isso, buscamos entender a ocasião e alinhar as possibilidades de cada pedido, para que o resultado combine com o momento que você deseja compartilhar."

CATEGORIES = {
    "bolos-personalizados": {
        "nav": "Bolos personalizados", "card": "Bolos de aniversário personalizados", "icon": "cake",
        "title": "Bolos Personalizados em Caieiras | Dona Vilma Bolos",
        "description": "Encomende bolos de aniversário personalizados, feitos artesanalmente com ingredientes selecionados. Consulte opções e disponibilidade para sua data.",
        "h1": "Bolos de aniversário personalizados em Caieiras",
        "intro": "Seu aniversário merece um bolo que tenha a sua cara. Na Dona Vilma Bolos, cada bolo é preparado artesanalmente com ingredientes selecionados, considerando as características da comemoração e as possibilidades de personalização.",
        "summary": "Um bolo que combina com a ocasião. Escolha referências de tema, estilo e sabores e consulte as possibilidades para sua encomenda.",
        "link": "Conhecer bolos personalizados", "cta": "Orçar meu bolo",
        "sections": [
            ("Um bolo para o seu tema", "Envie uma referência de cores, decoração ou estilo. Vamos conversar sobre como adaptar a ideia à sua encomenda."),
            ("Escolha os detalhes da sua comemoração", [
                ("Tema e decoração", "Conte como você imagina o bolo e compartilhe referências."),
                ("Tamanho e porções", "Informe o número aproximado de convidados para conversarmos sobre as opções."),
                ("Sabores e recheios", "Compartilhe suas preferências. As opções são confirmadas durante o atendimento."),
            ]),
            ("Solicite um orçamento de bolo personalizado", "Informe a data e suas referências para consultarmos as possibilidades."),
        ],
    },
    "bolos-para-eventos": {
        "nav": "Bolos para eventos", "card": "Bolos para confraternizações e eventos", "icon": "spark",
        "title": "Bolos para Eventos em Caieiras | Dona Vilma Bolos",
        "description": "Bolos artesanais para confraternizações e eventos. Conte sobre sua comemoração e solicite um orçamento sob encomenda.",
        "h1": "Bolos artesanais para confraternizações e eventos",
        "intro": "Confraternizações, encontros e comemorações ficam ainda mais especiais quando há um bolo para compartilhar. Preparamos bolos artesanais sob encomenda, considerando a ocasião e as características do pedido.",
        "summary": "De encontros em família a comemorações de equipes, um bolo artesanal é uma maneira especial de compartilhar bons momentos.",
        "link": "Conhecer bolos para eventos", "cta": "Solicitar orçamento para evento",
        "sections": [
            ("Celebrações pessoais e confraternizações", "Para encontros em família, aniversários coletivos e outras ocasiões comemorativas."),
            ("Comemorações de equipes e eventos", "Conte sobre o evento, a quantidade estimada de convidados e as referências desejadas. A disponibilidade e a capacidade de produção serão avaliadas."),
            ("Planeje o bolo e os doces", "Consulte também nossas opções de doces artesanais para completar a mesa."),
            ("Consulte a disponibilidade para sua data", "O orçamento será combinado conforme o pedido."),
        ],
    },
    "doces-para-festas": {
        "nav": "Doces para festas", "card": "Doces para festas", "icon": "sweet",
        "title": "Doces para Festas em Caieiras | Dona Vilma Bolos",
        "description": "Brigadeiros, beijinhos e outros doces artesanais para sua festa em Caieiras. Produção sob encomenda. Solicite seu orçamento.",
        "h1": "Doces artesanais para festas em Caieiras",
        "intro": "Pequenos no tamanho, especiais em cada detalhe. Nossos doces artesanais são preparados com ingredientes selecionados para acompanhar aniversários, confraternizações e outras comemorações.",
        "summary": "Brigadeiros, beijinhos e outros doces artesanais para compor a mesa e acompanhar as celebrações.",
        "link": "Conhecer nossos doces", "cta": "Orçar doces para minha festa",
        "sections": [
            ("Brigadeiros", "Um clássico das festas brasileiras. Consulte as opções disponíveis para compor sua mesa de doces."),
            ("Beijinhos", "Mais uma opção tradicional para compartilhar e celebrar."),
            ("Outros doces para sua festa", "Converse com a confeitaria sobre opções de sabores, variedades e quantidades disponíveis."),
            ("Combine seus doces com o bolo", "Planeje os itens da comemoração em uma mesma conversa de orçamento."),
            ("Faça sua encomenda", "Informe a data e a quantidade aproximada."),
        ],
    },
}

PAGES = {
    "": ("Início", "Dona Vilma Bolos | Confeitaria Artesanal em Caieiras", "Bolos personalizados, brigadeiros e doces para festas em Caieiras. Produção artesanal com ingredientes selecionados, exclusivamente sob encomenda.", "Bolos e doces artesanais em Caieiras para celebrar momentos especiais"),
    **{slug: (item["nav"], item["title"], item["description"], item["h1"]) for slug, item in CATEGORIES.items()},
    "sobre": ("Sobre", "Sobre a Dona Vilma Bolos | Confeitaria Artesanal", "Conheça a Dona Vilma Bolos, confeitaria artesanal de Caieiras que prepara bolos e doces com ingredientes selecionados, exclusivamente sob encomenda.", "Conheça a Dona Vilma Bolos"),
    "encomendas": ("Encomendas", "Encomendas de Bolos e Doces | Dona Vilma Bolos", "Saiba como encomendar bolos e doces artesanais em Caieiras, consulte a disponibilidade para sua data e solicite um orçamento personalizado.", "Como encomendar seus bolos e doces"),
    "galeria": ("Galeria", "Galeria de Bolos e Doces | Dona Vilma Bolos", "Inspire-se com bolos personalizados e doces artesanais produzidos pela Dona Vilma Bolos e planeje sua encomenda.", "Inspire-se com nossos bolos e doces"),
    "404.html": ("Página não encontrada", "Página não encontrada | Dona Vilma Bolos", "Volte ao início para conhecer nossos bolos e doces artesanais.", "Não encontramos esta página"),
}

PRODUCTS = {slug: item["card"] for slug, item in CATEGORIES.items()} | {
    "combinacao": "Combinação de bolo e doces", "outro": "Outro",
}
STEPS = [
    ("Conte sobre sua comemoração", "Informe a data, o tipo de produto e a quantidade aproximada de pessoas ou doces."),
    ("Compartilhe suas preferências", "Envie referências de decoração, tema ou sabores desejados."),
    ("Receba a proposta", "Consulte valores, possibilidades, prazo e disponibilidade diretamente com a confeitaria."),
    ("Confirme sua encomenda", "A produção será combinada após a confirmação das condições do pedido."),
]
FAQ = [
    ("Vocês têm bolos ou doces à pronta entrega?", "Não. Todos os nossos produtos são feitos exclusivamente sob encomenda. Consulte a disponibilidade para a data desejada."),
    ("Com quanto tempo de antecedência devo pedir?", "A antecedência depende do tipo de encomenda e da agenda. Entre em contato assim que definir a data da comemoração."),
    ("Posso escolher tema, tamanho e sabores do bolo?", "Envie suas preferências e referências. As opções e a viabilidade serão alinhadas durante o orçamento."),
    ("Quais doces posso encomendar?", "Trabalhamos com brigadeiros, beijinhos e outros doces para festas. Consulte as opções para sua encomenda."),
    ("Quanto custa um bolo personalizado?", "O orçamento depende do tamanho, dos sabores, da decoração e da quantidade."),
    ("Vocês fazem entrega?", "Consulte as possibilidades de entrega ou retirada e as condições para seu endereço ou evento durante o atendimento."),
    ("Como informar restrições alimentares?", "Informe alergias ou restrições diretamente à confeitaria antes de confirmar o pedido. A possibilidade de atendimento e os cuidados precisam ser avaliados. Não garantimos ausência de alérgenos ou contaminação cruzada sem avaliação."),
]
