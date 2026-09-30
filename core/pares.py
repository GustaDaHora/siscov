from datetime import date
try:
    from core.ementas import UNEMAT_EMENTAS, UFMT_EMENTAS, EC_UFMT_EMENTAS, UFR_EMENTAS, UCB_EMENTAS
except ImportError:
    from ementas import UNEMAT_EMENTAS, UFMT_EMENTAS, EC_UFMT_EMENTAS, UFR_EMENTAS, UCB_EMENTAS

HOJE = date.today().isoformat()

# PARES DE DISCIPLINAS
# Organização: (UFMT → UNEMAT), (EC UFMT → UNEMAT), (UFR → UNEMAT) e (outras IES → UNEMAT)
pares = [

    # =========================================================================
    # BLOCO 1 — UFMT → UNEMAT  (pares do núcleo do projeto)
    # Fonte: Seção 7.1 do resumo estruturado do PPC UNEMAT
    # =========================================================================

    # --- PROG ---
    {
        "disciplina_origem":     "Algoritmos I",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Algoritmos I"],
        "carga_horaria_origem":  96,
        "nota_origem":           7.5,
        "ano_conclusao":         2023,
        "area_origem":           "PROG",
        "disciplina_destino":    "Algoritmo e Laboratório de Programação I",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Algoritmo e Laboratório de Programação I"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "Conteúdo equivalente: ambas cobrem algoritmos, tipos de dados, "
                                 "estruturas de controle e vetores. UFMT tem carga maior (96h vs 60h) "
                                 "— proporção > 1 favorece aproveitamento. Ementa de origem cobre "
                                 "tudo que a destino exige.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Algoritmos II",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Algoritmos II"],
        "carga_horaria_origem":  96,
        "nota_origem":           7.0,
        "ano_conclusao":         2023,
        "area_origem":           "PROG",
        "disciplina_destino":    "Algoritmo e Laboratório de Programação II",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Algoritmo e Laboratório de Programação II"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "Conteúdo equivalente: subprogramas, recursividade, estruturas "
                                 "dinâmicas, ponteiros e arquivos presentes em ambas as ementas. "
                                 "CH_origem (96h) > CH_destino (60h) — favorável.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Estrutura de Dados",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Estrutura de Dados"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.0,
        "ano_conclusao":         2023,
        "area_origem":           "PROG",
        "disciplina_destino":    "Estrutura de Dados I",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Estrutura de Dados I"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "A disciplina UFMT (64h) cobre o conteúdo de Estrutura de Dados I "
                                 "UNEMAT (listas, pilhas, filas) e vai além. Proporção 64/60 = 1.07 — "
                                 "carga suficiente. Aproveitamento parcial para a disciplina I; "
                                 "conteúdo avançado (árvores, grafos) pode cobrir também ED II.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Estrutura de Dados",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Estrutura de Dados"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.0,
        "ano_conclusao":         2023,
        "area_origem":           "PROG",
        "disciplina_destino":    "Estrutura de Dados II",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Estrutura de Dados II"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "Ementa UFMT cobre árvores, hash e grafos — núcleo de ED II UNEMAT. "
                                 "Carga 64h vs 60h favorável. Aproveitamento válido em conjunto com ED I.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Programação Orientada a Objetos",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Programação Orientada a Objetos"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2023,
        "area_origem":           "PROG",
        "disciplina_destino":    "Programação Orientada a Objetos",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Programação Orientada a Objetos"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "Ementas quase idênticas: classes, objetos, encapsulamento, herança, "
                                 "polimorfismo, interfaces. Proporção 64/60 = 1.07 — favorável.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Projeto e Análise de Algoritmos",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Projeto e Análise de Algoritmos"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2023,
        "area_origem":           "PROG",
        "disciplina_destino":    "Análise de Algoritmos",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Análise de Algoritmos"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "Notações O, Omega, Theta e análise assintótica presentes em ambas. "
                                 "UFMT inclui conteúdo extra (Programação Dinâmica, NP-completude). "
                                 "Proporção 64/60 = 1.07 — favorável.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },

    # --- MAT ---
    {
        "disciplina_origem":     "Cálculo I",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Cálculo I"],
        "carga_horaria_origem":  96,
        "nota_origem":           7.0,
        "ano_conclusao":         2023,
        "area_origem":           "MAT",
        "disciplina_destino":    "Cálculo Diferencial e Integral I",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Cálculo Diferencial e Integral I"],
        "carga_horaria_destino": 60,
        "area_destino":          "MAT",
        "equivalente":           1,
        "motivo":                "Derivadas, integrais indefinidas e definidas presentes em ambas. "
                                 "UFMT 96h > UNEMAT 60h — favorável ao aproveitamento.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Cálculo II",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Cálculo II"],
        "carga_horaria_origem":  96,
        "nota_origem":           6.5,
        "ano_conclusao":         2023,
        "area_origem":           "MAT",
        "disciplina_destino":    "Cálculo Diferencial e Integral II",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Cálculo Diferencial e Integral II"],
        "carga_horaria_destino": 60,
        "area_destino":          "MAT",
        "equivalente":           0,   # era 1 — TF-IDF está certo: séries ≠ multivariável
        "motivo":                "Conteúdos distintos: Cálculo II UFMT = séries numéricas e séries de "
                                 "Taylor. Cálculo II UNEMAT = funções de várias variáveis, derivadas "
                                 "parciais e integrais múltiplas. Títulos iguais, conteúdos diferentes — "
                                 "caso que exige análise manual obrigatória.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Vetores e Geometria Analítica A",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Vetores e Geometria Analítica A"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.0,
        "ano_conclusao":         2023,
        "area_origem":           "MAT",
        "disciplina_destino":    "Geometria Analítica",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Geometria Analítica"],
        "carga_horaria_destino": 60,
        "area_destino":          "MAT",
        "equivalente":           1,
        "motivo":                "Vetores, produto escalar/vetorial/misto, retas, planos e cônicas "
                                 "aparecem em ambas. Proporção 64/60 = 1.07 — favorável.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Introdução à Álgebra Linear",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Introdução à Álgebra Linear"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2023,
        "area_origem":           "MAT",
        "disciplina_destino":    "Álgebra Linear",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Álgebra Linear"],
        "carga_horaria_destino": 60,
        "area_destino":          "MAT",
        "equivalente":           1,
        "motivo":                "Espaços vetoriais, transformações lineares e autovalores cobertos "
                                 "em ambas. UFMT tem mais conteúdo (autovalores explícitos). "
                                 "Proporção 64/60 = 1.07 — favorável.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Fundamentos Matemáticos da Computação",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Fundamentos Matemáticos da Computação"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.0,
        "ano_conclusao":         2023,
        "area_origem":           "MAT",
        "disciplina_destino":    "Matemática Discreta",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Matemática Discreta"],
        "carga_horaria_destino": 60,
        "area_destino":          "MAT",
        "equivalente":           1,
        "motivo":                "Conjuntos, relações, funções, indução e grupos cobertos em ambas. "
                                 "UNEMAT inclui Teoria dos Códigos e Domínios não presentes na UFMT, "
                                 "mas o núcleo é compatível. Proporção 64/60 = 1.07.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Probabilidade e Estatística",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Probabilidade e Estatística"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2023,
        "area_origem":           "MAT",
        "disciplina_destino":    "Estatística I",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Estatística I"],
        "carga_horaria_destino": 60,
        "area_destino":          "MAT",
        "equivalente":           1,
        "motivo":                "Probabilidade, distribuições, estimação e inferência presentes "
                                 "em ambas. Proporção 64/60 = 1.07 — favorável.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Métodos Computacionais",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Métodos Computacionais"],
        "carga_horaria_origem":  64,
        "nota_origem":           6.5,
        "ano_conclusao":         2023,
        "area_origem":           "MAT",
        "disciplina_destino":    "Cálculo Numérico",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Cálculo Numérico"],
        "carga_horaria_destino": 60,
        "area_destino":          "MAT",
        "equivalente":           1,
        "motivo":                "Raízes de funções, sistemas lineares, ajuste de curvas e integração "
                                 "numérica cobertos em ambas. Proporção 64/60 = 1.07 — favorável.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },

    # --- BD ---
    {
        "disciplina_origem":     "Banco de Dados",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Banco de Dados"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.0,
        "ano_conclusao":         2023,
        "area_origem":           "BD",
        "disciplina_destino":    "Introdução a Banco de Dados",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Introdução a Banco de Dados"],
        "carga_horaria_destino": 60,
        "area_destino":          "BD",
        "equivalente":           1,
        "motivo":                "Modelo relacional, álgebra relacional, SQL e normalização presentes "
                                 "em ambas. Proporção 64/60 = 1.07 — favorável.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Projeto de Banco de Dados",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Projeto de Banco de Dados"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2023,
        "area_origem":           "BD",
        "disciplina_destino":    "Laboratório de Banco de Dados",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Laboratório de Banco de Dados"],
        "carga_horaria_destino": 60,
        "area_destino":          "BD",
        "equivalente":           1,
        "motivo":                "SQL avançado, transações, controle de concorrência, índices e "
                                 "tuning presentes em ambas. UFMT mais orientada a projeto, UNEMAT "
                                 "mais a laboratório, mas o núcleo técnico é compatível.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },

    # --- SI ---
    {
        "disciplina_origem":     "Sistemas Operacionais",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Sistemas Operacionais"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2023,
        "area_origem":           "SI",
        "disciplina_destino":    "Sistemas Operacionais",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Sistemas Operacionais"],
        "carga_horaria_destino": 60,
        "area_destino":          "SI",
        "equivalente":           1,
        "motivo":                "Processos, gerência de memória, memória virtual, arquivos e E/S "
                                 "cobertos em ambas. Proporção 64/60 = 1.07 — favorável.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Redes de Computadores I",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Redes de Computadores I"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2023,
        "area_origem":           "SI",
        "disciplina_destino":    "Introdução à Rede de Computadores",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Introdução à Rede de Computadores"],
        "carga_horaria_destino": 60,
        "area_destino":          "SI",
        "equivalente":           1,
        "motivo":                "Topologias, modelos em camadas, interconexão de redes e protocolos "
                                 "presentes em ambas. UNEMAT tem mais detalhe em TCP/UDP. "
                                 "Proporção 64/60 = 1.07 — favorável.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Sistemas Distribuídos",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Sistemas Distribuídos"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2023,
        "area_origem":           "SI",
        "disciplina_destino":    "Sistemas Distribuídos",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Sistemas Distribuídos"],
        "carga_horaria_destino": 60,
        "area_destino":          "SI",
        "equivalente":           1,
        "motivo":                "Exclusão mútua, concorrência, tolerância a falhas e comunicação "
                                 "distribuída cobertos em ambas. UNEMAT inclui middleware e IoT. "
                                 "Proporção 64/60 = 1.07 — favorável.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Sistemas de Informação",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Sistemas de Informação"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2023,
        "area_origem":           "SI",
        "disciplina_destino":    "Fundamentos de Sistemas",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Fundamentos de Sistemas"],
        "carga_horaria_destino": 60,
        "area_destino":          "SI",
        "equivalente":           1,
        "motivo":                "Teoria da informação, classificação de sistemas de informação, SI "
                                 "gerenciais e apoio à decisão presentes em ambas. UFMT mais ampla "
                                 "(governança, segurança). Proporção 64/60 = 1.07.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },

    # --- ENG ---
    {
        "disciplina_origem":     "Engenharia de Software",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Engenharia de Software"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2023,
        "area_origem":           "ENG",
        "disciplina_destino":    "Engenharia de Software I",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Engenharia de Software I"],
        "carga_horaria_destino": 60,
        "area_destino":          "ENG",
        "equivalente":           1,
        "motivo":                "Processos de software, UML, qualidade e gerência de projetos "
                                 "cobertos em ambas. UFMT abrange toda a ES I e parte da ES II "
                                 "UNEMAT. Proporção 64/60 = 1.07 — favorável.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },

    # --- IA ---
    {
        "disciplina_origem":     "Inteligência Artificial",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Inteligência Artificial"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.0,
        "ano_conclusao":         2023,
        "area_origem":           "IA",
        "disciplina_destino":    "Inteligência Computacional",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Inteligência Computacional"],
        "carga_horaria_destino": 60,
        "area_destino":          "IA",
        "equivalente":           1,
        "motivo":                "Representação do conhecimento, busca, aprendizado de máquina e "
                                 "redes neurais presentes em ambas. UNEMAT inclui Fuzzy e PLN "
                                 "explicitamente. Proporção 64/60 = 1.07 — favorável.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },

    # --- CG ---
    {
        "disciplina_origem":     "Computação Gráfica",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Computação Gráfica"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2023,
        "area_origem":           "CG",
        "disciplina_destino":    "Computação Gráfica",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Computação Gráfica"],
        "carga_horaria_destino": 60,
        "area_destino":          "CG",
        "equivalente":           1,
        "motivo":                "Transformações 2D e 3D, projeções, modelos, iluminação e remoção "
                                 "de superfícies ocultas em ambas. Proporção 64/60 = 1.07.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },

    # --- HW ---
    {
        "disciplina_origem":     "Arquitetura de Computadores I",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Arquitetura de Computadores I"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2023,
        "area_origem":           "HW",
        "disciplina_destino":    "Arquitetura e Organização de Computadores",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Arquitetura e Organização de Computadores"],
        "carga_horaria_destino": 60,
        "area_destino":          "HW",
        "equivalente":           1,
        "motivo":                "Memória, UCP, E/S, endereçamento e interrupções presentes em ambas. "
                                 "UNEMAT inclui RISC/CISC e pipeline que são cobertos em Arq II UFMT. "
                                 "Proporção 64/60 = 1.07 — aproveitamento parcial recomendado.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Arquitetura de Computadores II",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Arquitetura de Computadores II"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2023,
        "area_origem":           "HW",
        "disciplina_destino":    "Arquitetura e Organização de Computadores",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Arquitetura e Organização de Computadores"],
        "carga_horaria_destino": 60,
        "area_destino":          "HW",
        "equivalente":           1,
        "motivo":                "Pipeline, RISC, superescalar e multicore da UFMT cobrem conteúdo "
                                 "avançado da UNEMAT. Em conjunto com Arq I UFMT, cobre 100% da "
                                 "disciplina UNEMAT. Proporção 64/60 = 1.07.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },

    # --- HUM ---
    {
        "disciplina_origem":     "Metodologia Científica",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Metodologia Científica"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.0,
        "ano_conclusao":         2023,
        "area_origem":           "HUM",
        "disciplina_destino":    "Metodologia de Pesquisa Científica",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Metodologia de Pesquisa Científica"],
        "carga_horaria_destino": 60,
        "area_destino":          "HUM",
        "equivalente":           1,
        "motivo":                "Tipos de pesquisa, elaboração de projetos e normatização ABNT "
                                 "presentes em ambas. UNEMAT mais extensa (paradigmas qualitativos, "
                                 "quantitativos e mistos). Proporção 64/60 = 1.07 — favorável.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },

    # --- IHC ---
    {
        "disciplina_origem":     "Interação Humano-Computador",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Interação Humano-Computador"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2023,
        "area_origem":           "SI",
        "disciplina_destino":    "Interação Homem e Computador",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Interação Homem e Computador"],
        "carga_horaria_destino": 60,
        "area_destino":          "SI",
        "equivalente":           1,
        "motivo":                "Usabilidade, estilos interativos, avaliação de interfaces e "
                                 "ergonomia presentes em ambas. UFMT mais sintética; UNEMAT inclui "
                                 "realidade virtual e ergonomia explicitamente. Proporção 64/60 = 1.07.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },

    # --- Teoria da Computação ---
    {
        "disciplina_origem":     "Teoria das Linguagens Formais, Autômatos e Computabilidade",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Teoria das Linguagens Formais, Autômatos e Computabilidade"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2023,
        "area_origem":           "PROG",
        "disciplina_destino":    "Teoria da Computação",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Teoria da Computação"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "AFD, AFND, expressões regulares, linguagens livres de contexto "
                                 "e Máquinas de Turing cobertos em ambas. UFMT mais detalhada. "
                                 "Proporção 64/60 = 1.07 — favorável.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },

    # =========================================================================
    # BLOCO 2 — NÃO EQUIVALÊNCIAS  (pares negativos para balancear o dataset)
    # =========================================================================
    {
        "disciplina_origem":     "Ciência de Dados",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         "Definição de Ciência de Dados. Aquisição e pré-processamento de "
                                 "dados. Análise exploratória de dados. Técnicas de Aprendizado de "
                                 "Máquina. Aprendizado Profundo e Estatística. Governança de Dados, "
                                 "Big Data, Visualização de dados. Aplicações.",
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2023,
        "area_origem":           "IA",
        "disciplina_destino":    "Introdução a Banco de Dados",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Introdução a Banco de Dados"],
        "carga_horaria_destino": 60,
        "area_destino":          "BD",
        "equivalente":           0,
        "motivo":                "Áreas distintas: Ciência de Dados vs Banco de Dados relacional. "
                                 "Big Data e machine learning não equivalem a modelagem ER e SQL "
                                 "introdutório. Similaridade de ementa baixa.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Redes de Computadores I",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Redes de Computadores I"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2023,
        "area_origem":           "SI",
        "disciplina_destino":    "Sistemas Operacionais",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Sistemas Operacionais"],
        "carga_horaria_destino": 60,
        "area_destino":          "SI",
        "equivalente":           0,
        "motivo":                "Redes de Computadores e Sistemas Operacionais são disciplinas "
                                 "distintas mesmo sendo da mesma área de infraestrutura. "
                                 "Ementas sem sobreposição relevante.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Compiladores",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         "Análise léxica. Análise sintática. Análise semântica e tabela de "
                                 "símbolos. Tratamento de erros. Tradução dirigida por sintaxe. "
                                 "Geração de código intermediário e otimização.",
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2023,
        "area_origem":           "PROG",
        "disciplina_destino":    "Linguagens de Programação",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        "Conceitos. Paradigmas de linguagens de programação: (Estruturada, "
                                 "Orientada a objetos, Funcionais, Lógicas, Orientada a eventos, "
                                 "Orientada a aspectos). Teoria dos tipos, estrutura básica das "
                                 "linguagens de programação.",
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           0,
        "motivo":                "Compiladores trata implementação (análise léxica, sintática, "
                                 "geração de código). Linguagens de Programação trata paradigmas e "
                                 "teoria dos tipos. Escopo completamente diferente apesar da área.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Engenharia de Software",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Engenharia de Software"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2023,
        "area_origem":           "ENG",
        "disciplina_destino":    "Engenharia de Software II",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Engenharia de Software II"],
        "carga_horaria_destino": 60,
        "area_destino":          "ENG",
        "equivalente":           0,
        "motivo":                "ES UFMT cobre o escopo de ES I UNEMAT (processos, UML, requisitos). "
                                 "ES II UNEMAT aborda CMMI, MPSBr, verificação e validação — conteúdo "
                                 "não presente de forma suficiente na ES UFMT. Equivalência parcial "
                                 "para ES I, não para ES II.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Tecnologia e Sociedade",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         "Aspectos sociais, econômicos, legais e profissionais de computação. "
                                 "Grupos minoritários na computação. Computação, sustentabilidade e "
                                 "meio ambiente. Direitos humanos na era digital. Ética profissional. "
                                 "Segurança, privacidade, direitos de propriedades.",
        "carga_horaria_origem":  64,
        "nota_origem":           8.0,
        "ano_conclusao":         2023,
        "area_origem":           "HUM",
        "disciplina_destino":    "Metodologia de Pesquisa Científica",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Metodologia de Pesquisa Científica"],
        "carga_horaria_destino": 60,
        "area_destino":          "HUM",
        "equivalente":           0,
        "motivo":                "Tecnologia e Sociedade trata ética profissional e impacto social. "
                                 "Metodologia de Pesquisa trata técnicas de investigação científica "
                                 "e normalização ABNT. Conteúdos distintos apesar da mesma área HUM.",
        "fonte":                 "PPC UFMT 2024 / PPC UNEMAT 2022",
    },

    # =========================================================================
    # BLOCO 3 — OUTRAS IES → UNEMAT  (ampliar diversidade e cobrir casos-limite)
    # =========================================================================
    {
        "disciplina_origem":     "Estruturas de Dados",
        "ies_origem":            "USP",
        "credenciado_mec":       1,
        "ementa_origem":         "Listas encadeadas simples e duplas. Pilhas e filas. Árvores "
                                 "binárias e de busca. Grafos. Algoritmos de busca e ordenação. "
                                 "Análise de complexidade de algoritmos.",
        "carga_horaria_origem":  60,
        "nota_origem":           7.5,
        "ano_conclusao":         2023,
        "area_origem":           "PROG",
        "disciplina_destino":    "Estrutura de Dados I",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Estrutura de Dados I"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "Listas, pilhas, filas e árvores presentes em ambas. Proporção = 1.0.",
        "fonte":                 "https://uspdigital.usp.br",
    },
    {
        "disciplina_origem":     "Lógica de Programação",
        "ies_origem":            "UFSCar",
        "credenciado_mec":       1,
        "ementa_origem":         "Conceitos básicos de lógica. Variáveis e constantes. Estruturas "
                                 "condicionais e de repetição. Vetores unidimensionais.",
        "carga_horaria_origem":  30,
        "nota_origem":           9.0,
        "ano_conclusao":         2023,
        "area_origem":           "PROG",
        "disciplina_destino":    "Algoritmo e Laboratório de Programação I",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Algoritmo e Laboratório de Programação I"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           0,
        "motivo":                "Carga horária insuficiente (30h vs 60h, proporção = 0.5, abaixo "
                                 "do mínimo de 75%). Ementa parcial: ausência de recursividade, "
                                 "funções e matrizes. Aproveitamento não recomendado.",
        "fonte":                 "https://dc.ufscar.br",
    },
    {
        "disciplina_origem":     "Cálculo I",
        "ies_origem":            "UFPR",
        "credenciado_mec":       1,
        "ementa_origem":         "Limites. Derivadas. Integral definida e indefinida.",
        "carga_horaria_origem":  45,
        "nota_origem":           5.5,
        "ano_conclusao":         2015,
        "area_origem":           "MAT",
        "disciplina_destino":    "Cálculo Diferencial e Integral I",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Cálculo Diferencial e Integral I"],
        "carga_horaria_destino": 60,
        "area_destino":          "MAT",
        "equivalente":           0,
        "motivo":                "Proporção de carga 45/60 = 0.75 (no limite mínimo). Ementa muito "
                                 "resumida — impossível confirmar cobertura completa. Cursada há "
                                 "10 anos (no limite do prazo). Tripla fragilidade: carga, ementa "
                                 "e prazo. Recomenda análise manual.",
        "fonte":                 "https://dcc.ufpr.br",
    },
    # =========================================================================
    # BLOCO 4 — EC UFMT → UNEMAT CC  (positivos)
    # Fonte: PPC EC UFMT 2026/1 × PPC CC UNEMAT 2022
    # Curso de origem: Engenharia de Computação — UFMT Várzea Grande
    # Nota: curso diferente (Eng.) mas disciplinas com núcleo equivalente ao CC
    # =========================================================================

    # --- PROG ---
    {
        "disciplina_origem":     "Algoritmos e Estruturas de Dados I",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Algoritmos e Estruturas de Dados I"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2024,
        "area_origem":           "PROG",
        "disciplina_destino":    "Algoritmo e Laboratório de Programação I",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Algoritmo e Laboratório de Programação I"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "Ambas cobrem algoritmos iterativos, pseudocódigo, estruturas de "
                                 "controle e implementação em linguagem de alto nível. Proporção "
                                 "64/60 = 1.07 — favorável.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Algoritmos e Estruturas de Dados II",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Algoritmos e Estruturas de Dados II"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2024,
        "area_origem":           "PROG",
        "disciplina_destino":    "Algoritmo e Laboratório de Programação II",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Algoritmo e Laboratório de Programação II"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "Ponteiros, alocação dinâmica, recursividade, listas ligadas, "
                                 "filas e pilhas cobertos em ambas. Proporção 64/60 = 1.07.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Algoritmos e Estruturas de Dados III",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Algoritmos e Estruturas de Dados III"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.0,
        "ano_conclusao":         2024,
        "area_origem":           "PROG",
        "disciplina_destino":    "Estrutura de Dados I",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Estrutura de Dados I"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "EC AED III abrange árvores, espalhamento e grafos — conteúdo "
                                 "que cobre ED I UNEMAT (listas, pilhas, filas) e vai além. "
                                 "Em conjunto com AED II cobre 100% de ED I. Proporção 64/60 = 1.07.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Algoritmos e Estruturas de Dados III",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Algoritmos e Estruturas de Dados III"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.0,
        "ano_conclusao":         2024,
        "area_origem":           "PROG",
        "disciplina_destino":    "Estrutura de Dados II",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Estrutura de Dados II"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "Árvores binárias de busca, AVL, árvores B, grafos e espalhamento "
                                 "presentes em ambas. Conteúdo de AED III cobre integralmente ED II. "
                                 "Proporção 64/60 = 1.07 — favorável.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Programação Orientada a Objetos EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Programação Orientada a Objetos EC"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.5,
        "ano_conclusao":         2024,
        "area_origem":           "PROG",
        "disciplina_destino":    "Programação Orientada a Objetos",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Programação Orientada a Objetos"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "Classes, objetos, encapsulamento, herança, interfaces e "
                                 "persistência de dados presentes em ambas. Ementas praticamente "
                                 "idênticas. Proporção 64/60 = 1.07.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Projeto e Análise de Algoritmos EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Projeto e Análise de Algoritmos EC"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2024,
        "area_origem":           "PROG",
        "disciplina_destino":    "Análise de Algoritmos",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Análise de Algoritmos"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "Análise de recorrências, invariantes, prova por indução, ordenação "
                                 "e algoritmos gulosos cobrem o núcleo de Análise de Algoritmos "
                                 "UNEMAT (notações O, Omega, Theta). Proporção 64/60 = 1.07.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Teoria da Computação EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Teoria da Computação EC"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2024,
        "area_origem":           "PROG",
        "disciplina_destino":    "Teoria da Computação",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Teoria da Computação"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "Linguagens regulares, linguagens livres de contexto, Máquinas de "
                                 "Turing e decidibilidade cobertos em ambas. Proporção 64/60 = 1.07.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },

    # --- MAT ---
    {
        "disciplina_origem":     "Cálculo I EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Cálculo I EC"],
        "carga_horaria_origem":  96,
        "nota_origem":           6.5,
        "ano_conclusao":         2024,
        "area_origem":           "MAT",
        "disciplina_destino":    "Cálculo Diferencial e Integral I",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Cálculo Diferencial e Integral I"],
        "carga_horaria_destino": 60,
        "area_destino":          "MAT",
        "equivalente":           1,
        "motivo":                "Limite, derivada, integral definida e indefinida cobertos em "
                                 "ambas. EC tem 96h vs 60h — proporção 1.6, muito favorável.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Álgebra Linear EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Álgebra Linear EC"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2024,
        "area_origem":           "MAT",
        "disciplina_destino":    "Álgebra Linear",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Álgebra Linear"],
        "carga_horaria_destino": 60,
        "area_destino":          "MAT",
        "equivalente":           1,
        "motivo":                "Espaços vetoriais, transformações lineares e diagonalização "
                                 "cobertos em ambas. EC inclui mudança de base explicitamente. "
                                 "Proporção 64/60 = 1.07.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Probabilidade e Estatística EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Probabilidade e Estatística EC"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2024,
        "area_origem":           "MAT",
        "disciplina_destino":    "Estatística I",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Estatística I"],
        "carga_horaria_destino": 60,
        "area_destino":          "MAT",
        "equivalente":           1,
        "motivo":                "Estatística descritiva, probabilidade, variáveis aleatórias, "
                                 "distribuições e estimação cobertos em ambas. Proporção 64/60 = 1.07.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Matemática Discreta EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Matemática Discreta EC"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2024,
        "area_origem":           "MAT",
        "disciplina_destino":    "Matemática Discreta",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Matemática Discreta"],
        "carga_horaria_destino": 60,
        "area_destino":          "MAT",
        "equivalente":           1,
        "motivo":                "Conjuntos, lógica de predicados, indução matemática e recorrência "
                                 "cobertos em ambas. UNEMAT tem escopo maior (Álgebra de Boole, "
                                 "Teoria dos Códigos), mas o núcleo é plenamente coberto. "
                                 "Proporção 64/60 = 1.07.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Cálculo Numérico EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Cálculo Numérico EC"],
        "carga_horaria_origem":  64,
        "nota_origem":           6.5,
        "ano_conclusao":         2024,
        "area_origem":           "MAT",
        "disciplina_destino":    "Cálculo Numérico",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Cálculo Numérico"],
        "carga_horaria_destino": 60,
        "area_destino":          "MAT",
        "equivalente":           1,
        "motivo":                "Raízes de funções, sistemas lineares, interpolação, ajuste de "
                                 "curvas e integração numérica cobertos em ambas. EC inclui EDO "
                                 "numericamente. Proporção 64/60 = 1.07.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },

    # --- BD ---
    {
        "disciplina_origem":     "Banco de Dados I EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Banco de Dados I EC"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.0,
        "ano_conclusao":         2024,
        "area_origem":           "BD",
        "disciplina_destino":    "Introdução a Banco de Dados",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Introdução a Banco de Dados"],
        "carga_horaria_destino": 60,
        "area_destino":          "BD",
        "equivalente":           1,
        "motivo":                "Modelo ER, modelo relacional, álgebra relacional, normalização "
                                 "e SQL cobertos em ambas. Proporção 64/60 = 1.07.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Banco de Dados II EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Banco de Dados II EC"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2024,
        "area_origem":           "BD",
        "disciplina_destino":    "Laboratório de Banco de Dados",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Laboratório de Banco de Dados"],
        "carga_horaria_destino": 60,
        "area_destino":          "BD",
        "equivalente":           1,
        "motivo":                "Armazenamento físico, indexação, controle de concorrência, "
                                 "recuperação de falhas e tuning cobertos em ambas. "
                                 "Proporção 64/60 = 1.07.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },

    # --- SI ---
    {
        "disciplina_origem":     "Sistemas Operacionais EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Sistemas Operacionais EC"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2024,
        "area_origem":           "SI",
        "disciplina_destino":    "Sistemas Operacionais",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Sistemas Operacionais"],
        "carga_horaria_destino": 60,
        "area_destino":          "SI",
        "equivalente":           1,
        "motivo":                "Processos, escalonamento, memória virtual, paginação, arquivos "
                                 "e E/S cobertos em ambas. Proporção 64/60 = 1.07.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Redes de Computadores EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Redes de Computadores EC"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2024,
        "area_origem":           "SI",
        "disciplina_destino":    "Introdução à Rede de Computadores",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Introdução à Rede de Computadores"],
        "carga_horaria_destino": 60,
        "area_destino":          "SI",
        "equivalente":           1,
        "motivo":                "Topologias, modelos de referência, roteamento, IP, TCP/UDP e "
                                 "aplicações cobertas em ambas. EC inclui programação em socket. "
                                 "Proporção 64/60 = 1.07.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },

    # --- HW ---
    {
        "disciplina_origem":     "Sistemas Digitais EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Sistemas Digitais EC"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2024,
        "area_origem":           "HW",
        "disciplina_destino":    "Sistemas Digitais",
        "ies_destino":           "UNEMAT",
        "ementa_destino":
            "Funções e Portas Lógicas. Circuitos Lógicos, Álgebra de Boole e Simplificação "
            "de Circuitos. Circuitos Combinacionais. Circuitos Sequenciais. Introdução aos "
            "microcontroladores.",
        "carga_horaria_destino": 60,
        "area_destino":          "HW",
        "equivalente":           1,
        "motivo":                "Álgebra de Boole, circuitos combinacionais e sequenciais cobertos "
                                 "em ambas. EC tem escopo maior (FPGA, memórias). "
                                 "Proporção 64/60 = 1.07.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },

    # --- ENG ---
    {
        "disciplina_origem":     "Introdução à Engenharia de Software EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Introdução à Engenharia de Software EC"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2024,
        "area_origem":           "ENG",
        "disciplina_destino":    "Engenharia de Software I",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Engenharia de Software I"],
        "carga_horaria_destino": 60,
        "area_destino":          "ENG",
        "equivalente":           1,
        "motivo":                "Metodologias, processos, qualidade e testes de software cobertos "
                                 "em ambas. EC cobre parte de ES I UNEMAT (processos, UML, métodos "
                                 "ágeis). Proporção 64/60 = 1.07.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },

    # --- IA ---
    {
        "disciplina_origem":     "Inteligência Artificial EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Inteligência Artificial EC"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.0,
        "ano_conclusao":         2024,
        "area_origem":           "IA",
        "disciplina_destino":    "Inteligência Computacional",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Inteligência Computacional"],
        "carga_horaria_destino": 60,
        "area_destino":          "IA",
        "equivalente":           1,
        "motivo":                "Agentes, busca, aprendizado supervisionado e não supervisionado "
                                 "cobertos em ambas. EC mais focada em ML moderno; UNEMAT inclui "
                                 "Fuzzy e PLN. Núcleo compartilhado suficiente. Proporção 64/60 = 1.07.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },

    # --- HUM ---
    {
        "disciplina_origem":     "Escrita Científica EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Escrita Científica EC"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.5,
        "ano_conclusao":         2024,
        "area_origem":           "HUM",
        "disciplina_destino":    "Metodologia de Pesquisa Científica",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Metodologia de Pesquisa Científica"],
        "carga_horaria_destino": 60,
        "area_destino":          "HUM",
        "equivalente":           1,
        "motivo":                "Redação de artigos científicos, normas ABNT e elaboração de "
                                 "projetos de pesquisa presentes em ambas. EC mais focada em "
                                 "produção escrita; UNEMAT inclui paradigmas de pesquisa. "
                                 "Sobreposição suficiente. Proporção 64/60 = 1.07.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },

    # =========================================================================
    # BLOCO 5 — EC UFMT → UNEMAT CC  (negativos)
    # Pares com título parecido ou mesma área mas conteúdo incompatível.
    # Fundamental para o NLP aprender a diferenciar por ementa, não por nome.
    # =========================================================================

    {
        # Caso crítico: títulos quase idênticos, conteúdos completamente diferentes.
        # Cálculo III EC = séries + EDO + Laplace ≠ Cálculo II UNEMAT = funções multivariável.
        "disciplina_origem":     "Cálculo III EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Cálculo III EC"],
        "carga_horaria_origem":  96,
        "nota_origem":           7.0,
        "ano_conclusao":         2024,
        "area_origem":           "MAT",
        "disciplina_destino":    "Cálculo Diferencial e Integral II",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Cálculo Diferencial e Integral II"],
        "carga_horaria_destino": 60,
        "area_destino":          "MAT",
        "equivalente":           0,
        "motivo":                "CASO CRÍTICO PARA NLP: títulos similares (Cálculo III vs "
                                 "Cálculo II), mesma área, CH favorável (96h vs 60h), mas conteúdos "
                                 "completamente distintos. EC Cálculo III = séries numéricas, EDO e "
                                 "Transformada de Laplace. UNEMAT Cálculo II = funções de várias "
                                 "variáveis, derivadas parciais e integrais múltiplas. Ementas sem "
                                 "sobreposição relevante — score NLP deve ser baixo.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },
    {
        # Mesma área (MAT), CH favorável, mas Cálculo II EC ≠ Cálculo I UNEMAT.
        # Cálculo II EC = multivariável. Cálculo I UNEMAT = univariável (derivada + integral).
        "disciplina_origem":     "Cálculo II EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Cálculo II EC"],
        "carga_horaria_origem":  96,
        "nota_origem":           6.0,
        "ano_conclusao":         2024,
        "area_origem":           "MAT",
        "disciplina_destino":    "Cálculo Diferencial e Integral I",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Cálculo Diferencial e Integral I"],
        "carga_horaria_destino": 60,
        "area_destino":          "MAT",
        "equivalente":           0,
        "motivo":                "Cálculo II EC (multivariável: derivadas parciais, gradiente, "
                                 "integrais múltiplas, Stokes) NÃO equivale ao Cálculo I UNEMAT "
                                 "(univariável: limites, derivada, integral simples). São fases "
                                 "diferentes da sequência de cálculo. Apesar da CH favorável, "
                                 "a ementa não cobre o conteúdo exigido.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },
    {
        # Organização de Computadores EC foca em linguagem de montagem, chipset, chamadas
        # de sistema — diferente do escopo de Arquitetura UNEMAT (RISC/CISC, pipeline, etc.)
        "disciplina_origem":     "Organização de Computadores EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Organização de Computadores EC"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2024,
        "area_origem":           "HW",
        "disciplina_destino":    "Arquitetura e Organização de Computadores",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Arquitetura e Organização de Computadores"],
        "carga_horaria_destino": 60,
        "area_destino":          "HW",
        "equivalente":           0,
        "motivo":                "EC Organização foca em linguagem de montagem, modo kernel/usuário, "
                                 "chipset, chamadas de sistema e proteção de memória. UNEMAT "
                                 "Arquitetura abrange RISC/CISC, pipeline, superescalar e "
                                 "multiprocessadores. Sobreposição insuficiente — cada disciplina "
                                 "cobre metades diferentes do espaço de conteúdo.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },
    {
        # CTS = Ciência, Tecnologia e Sociedade ≠ Metodologia de Pesquisa
        # Mesma área HUM, mas ementas sem sobreposição. CTS também tem CH 32h vs 60h.
        "disciplina_origem":     "Ciência Tecnologia e Sociedade EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Ciência Tecnologia e Sociedade EC"],
        "carga_horaria_origem":  32,
        "nota_origem":           8.0,
        "ano_conclusao":         2024,
        "area_origem":           "HUM",
        "disciplina_destino":    "Metodologia de Pesquisa Científica",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Metodologia de Pesquisa Científica"],
        "carga_horaria_destino": 60,
        "area_destino":          "HUM",
        "equivalente":           0,
        "motivo":                "Dupla incompatibilidade: (1) CH insuficiente 32h vs 60h, proporção "
                                 "0.53 — abaixo do mínimo de 0.75. (2) Conteúdos sem sobreposição: "
                                 "CTS aborda impacto social da tecnologia, diversidade e legislação; "
                                 "Metodologia aborda tipos de pesquisa, coleta de dados e ABNT.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },
    {
        # Microcontroladores EC é hardware embarcado (programação Assembly, ADC, PWM, FPGA).
        # Tentativa de equivaler a Análise de Algoritmos UNEMAT (complexidade, notações O).
        # Área diferente, ementa completamente diferente.
        "disciplina_origem":     "Microcontroladores EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Microcontroladores EC"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2024,
        "area_origem":           "HW",
        "disciplina_destino":    "Análise de Algoritmos",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Análise de Algoritmos"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           0,
        "motivo":                "Áreas completamente distintas: HW vs PROG. Microcontroladores "
                                 "trata ADC, PWM, Assembly e FPGA. Análise de Algoritmos trata "
                                 "complexidade computacional e notações assintóticas. Nenhuma "
                                 "sobreposição de conteúdo.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },
    {
        # Sistemas Embarcados EC → Computação Gráfica UNEMAT: áreas completamente diferentes.
        "disciplina_origem":     "Sistemas Embarcados EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Sistemas Embarcados EC"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2024,
        "area_origem":           "HW",
        "disciplina_destino":    "Computação Gráfica",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Computação Gráfica"],
        "carga_horaria_destino": 60,
        "area_destino":          "CG",
        "equivalente":           0,
        "motivo":                "Áreas distintas: HW vs CG. Sistemas Embarcados trata arquitetura "
                                 "de hardware, RTOS e ciclo de desenvolvimento embarcado. Computação "
                                 "Gráfica trata transformações geométricas, iluminação e renderização. "
                                 "Zero sobreposição de conteúdo.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },
    {
        # Inteligência Artificial EC → Introdução a Banco de Dados UNEMAT.
        # Área IA vs BD — caso para o NLP aprender que mesmo com CH favorável,
        # conteúdos completamente diferentes = não equivalente.
        "disciplina_origem":     "Inteligência Artificial EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Inteligência Artificial EC"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.0,
        "ano_conclusao":         2024,
        "area_origem":           "IA",
        "disciplina_destino":    "Introdução a Banco de Dados",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Introdução a Banco de Dados"],
        "carga_horaria_destino": 60,
        "area_destino":          "BD",
        "equivalente":           0,
        "motivo":                "Áreas distintas: IA vs BD. Inteligência Artificial trata agentes, "
                                 "busca heurística e aprendizado de máquina. Banco de Dados trata "
                                 "modelo relacional, SQL e normalização. Nenhuma sobreposição.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },
    {
        # Banco de Dados I EC → Sistemas Operacionais UNEMAT.
        # Mesmo padrão de área diferente. Útil para o NLP aprender a separar BD de SI.
        "disciplina_origem":     "Banco de Dados I EC",
        "ies_origem":            "UFMT-EC",
        "credenciado_mec":       1,
        "ementa_origem":         EC_UFMT_EMENTAS["Banco de Dados I EC"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2024,
        "area_origem":           "BD",
        "disciplina_destino":    "Sistemas Operacionais",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Sistemas Operacionais"],
        "carga_horaria_destino": 60,
        "area_destino":          "SI",
        "equivalente":           0,
        "motivo":                "Áreas distintas: BD vs SI. Banco de Dados I trata modelagem, "
                                 "álgebra relacional e SQL. Sistemas Operacionais trata processos, "
                                 "memória virtual e escalonamento. Sem sobreposição.",
        "fonte":                 "PPC EC UFMT 2026 / PPC CC UNEMAT 2022",
    },

    # =========================================================================
    # BLOCO 6 — NEGATIVOS ADICIONAIS  (casos-limite para calibrar o modelo NLP)
    # Pares cross-área, ementa-similar-mas-diferente, e casos de prazo/nota.
    # =========================================================================

    {
        # Computação Gráfica UFMT CC → Sistemas Operacionais UNEMAT.
        # Mesma IES (UFMT), mesma sigla, mas áreas completamente diferentes.
        "disciplina_origem":     "Computação Gráfica",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Computação Gráfica"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2023,
        "area_origem":           "CG",
        "disciplina_destino":    "Sistemas Operacionais",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Sistemas Operacionais"],
        "carga_horaria_destino": 60,
        "area_destino":          "SI",
        "equivalente":           0,
        "motivo":                "Áreas distintas: CG vs SI. Computação Gráfica trata transformações "
                                 "geométricas, projeções e renderização. Sistemas Operacionais trata "
                                 "processos, memória e dispositivos. Sem sobreposição.",
        "fonte":                 "PPC UFMT CC 2024 / PPC UNEMAT 2022",
    },
    {
        # Inteligência Artificial UFMT CC → Introdução a Banco de Dados UNEMAT.
        # IA vs BD: caso importante para a árvore de decisão (áreas diferentes).
        "disciplina_origem":     "Inteligência Artificial",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Inteligência Artificial"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.5,
        "ano_conclusao":         2023,
        "area_origem":           "IA",
        "disciplina_destino":    "Introdução a Banco de Dados",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Introdução a Banco de Dados"],
        "carga_horaria_destino": 60,
        "area_destino":          "BD",
        "equivalente":           0,
        "motivo":                "IA vs BD: representação do conhecimento e aprendizado de máquina "
                                 "não equivalem a modelagem relacional e SQL. Área e ementa "
                                 "incompatíveis mesmo com CH favorável.",
        "fonte":                 "PPC UFMT CC 2024 / PPC UNEMAT 2022",
    },
    {
        # Sistemas de Informação UFMT → Metodologia de Pesquisa UNEMAT.
        # Mesma área HUM, mas conteúdos distintos. Caso tricky para o NLP.
        "disciplina_origem":     "Sistemas de Informação",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Sistemas de Informação"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2023,
        "area_origem":           "SI",
        "disciplina_destino":    "Metodologia de Pesquisa Científica",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Metodologia de Pesquisa Científica"],
        "carga_horaria_destino": 60,
        "area_destino":          "HUM",
        "equivalente":           0,
        "motivo":                "Áreas SI vs HUM. Sistemas de Informação trata governança de TI, "
                                 "planejamento estratégico e inteligência competitiva. Metodologia "
                                 "trata técnicas de pesquisa científica e ABNT. Sem sobreposição.",
        "fonte":                 "PPC UFMT CC 2024 / PPC UNEMAT 2022",
    },
    {
        # Engenharia de Software UFMT → Sistemas Distribuídos UNEMAT.
        # Mesma macro-área (sistemas), mas conteúdos distintos.
        "disciplina_origem":     "Engenharia de Software",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Engenharia de Software"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2023,
        "area_origem":           "ENG",
        "disciplina_destino":    "Sistemas Distribuídos",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Sistemas Distribuídos"],
        "carga_horaria_destino": 60,
        "area_destino":          "SI",
        "equivalente":           0,
        "motivo":                "ENG vs SI: Engenharia de Software trata ciclo de vida, qualidade "
                                 "e testes. Sistemas Distribuídos trata concorrência, sockets e "
                                 "tolerância a falhas. Sem sobreposição de conteúdo.",
        "fonte":                 "PPC UFMT CC 2024 / PPC UNEMAT 2022",
    },
    {
        # Redes de Computadores UFMT → Engenharia de Software I UNEMAT.
        # Mesma IES, áreas completamente diferentes.
        "disciplina_origem":     "Redes de Computadores I",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Redes de Computadores I"],
        "carga_horaria_origem":  64,
        "nota_origem":           6.5,
        "ano_conclusao":         2023,
        "area_origem":           "SI",
        "disciplina_destino":    "Engenharia de Software I",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Engenharia de Software I"],
        "carga_horaria_destino": 60,
        "area_destino":          "ENG",
        "equivalente":           0,
        "motivo":                "SI vs ENG: topologias de rede e protocolos TCP/IP não têm relação "
                                 "com processos de desenvolvimento de software e UML. "
                                 "Ementa e área incompatíveis.",
        "fonte":                 "PPC UFMT CC 2024 / PPC UNEMAT 2022",
    },
    {
        # Algoritmos I UFMT → Sistemas Operacionais UNEMAT.
        # CH favorável (96h), mas área PROG vs SI — NLP deve detectar diferença de ementa.
        "disciplina_origem":     "Algoritmos I",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Algoritmos I"],
        "carga_horaria_origem":  96,
        "nota_origem":           9.0,
        "ano_conclusao":         2023,
        "area_origem":           "PROG",
        "disciplina_destino":    "Sistemas Operacionais",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Sistemas Operacionais"],
        "carga_horaria_destino": 60,
        "area_destino":          "SI",
        "equivalente":           0,
        "motivo":                "PROG vs SI: algoritmos e tipos de dados não equivalem a gerência "
                                 "de processos e memória virtual. CH favorável (96h vs 60h) mas "
                                 "ementa e área incompatíveis. Caso para validar que CH sozinha "
                                 "não decide a equivalência.",
        "fonte":                 "PPC UFMT CC 2024 / PPC UNEMAT 2022",
    },
    {
        # Caso de nota reprovada: ementa e CH ok, mas nota abaixo do mínimo.
        "disciplina_origem":     "Estrutura de Dados",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Estrutura de Dados"],
        "carga_horaria_origem":  64,
        "nota_origem":           4.5,
        "ano_conclusao":         2023,
        "area_origem":           "PROG",
        "disciplina_destino":    "Estrutura de Dados I",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Estrutura de Dados I"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           0,
        "motivo":                "Ementa e CH compatíveis, mas nota de origem 4.5 está abaixo do "
                                 "mínimo de 5.0 (RQ-NORM-05). Aproveitamento bloqueado por nota "
                                 "insuficiente, independente do conteúdo.",
        "fonte":                 "PPC UFMT CC 2024 / PPC UNEMAT 2022",
    },
    {
        # Caso de prazo vencido: ementa e CH ok, mas cursada há 12 anos.
        "disciplina_origem":     "Inteligência Artificial",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Inteligência Artificial"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.0,
        "ano_conclusao":         2012,
        "area_origem":           "IA",
        "disciplina_destino":    "Inteligência Computacional",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Inteligência Computacional"],
        "carga_horaria_destino": 60,
        "area_destino":          "IA",
        "equivalente":           0,
        "motivo":                "Ementa e CH compatíveis, mas disciplina cursada há 14 anos "
                                 "(2012), ultrapassando o prazo máximo de 10 anos (RQ-NORM-05). "
                                 "Em IA, onde o estado da arte evolui rapidamente, o prazo vencido "
                                 "é particularmente relevante.",
        "fonte":                 "PPC UFMT CC 2024 / PPC UNEMAT 2022",
    },

    # --- HARD NEGATIVES (Sintéticos / Borda de Decisão) ---
    {
        "disciplina_origem": "Cálculo I EC",
        "ies_origem": "UFMT-EC",
        "credenciado_mec": 1,
        "ementa_origem":         EC_UFMT_EMENTAS["Cálculo I EC"],
        "carga_horaria_origem": 64,
        "nota_origem": 8.0,
        "ano_conclusao": 2024,
        "area_origem": "MAT",
        "disciplina_destino": "Cálculo Diferencial e Integral II",
        "ies_destino": "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Cálculo Diferencial e Integral II"],
        "carga_horaria_destino": 60,
        "area_destino": "MAT",
        "equivalente": 0,
        "motivo": "HARD NEGATIVE: Nomes parecidos (Cálculo), mas conteúdos de Cálculo I (derivadas/integrais simples) não cobrem Cálculo II (várias variáveis).",
        "fonte": "N/A",
        "data_coleta": "2026-05-14"
    },
    {
        "disciplina_origem": "Algoritmos I",
        "ies_origem": "UFMT",
        "credenciado_mec": 1,
        "ementa_origem":         UFMT_EMENTAS["Algoritmos I"],
        "carga_horaria_origem": 60,
        "nota_origem": 7.5,
        "ano_conclusao": 2023,
        "area_origem": "PROG",
        "disciplina_destino": "Estrutura de Dados I",
        "ies_destino": "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Estrutura de Dados I"],
        "carga_horaria_destino": 60,
        "area_destino": "PROG",
        "equivalente": 0,
        "motivo": "HARD NEGATIVE: Ambas de programação, mas Algoritmos I (básico) não cobre Estrutura de Dados (pilhas, filas, listas).",
        "fonte": "N/A",
        "data_coleta": "2026-05-14"
    },
    {
        "disciplina_origem": "Banco de Dados II EC",
        "ies_origem": "UFMT-EC",
        "credenciado_mec": 1,
        "ementa_origem":         EC_UFMT_EMENTAS["Banco de Dados II EC"],
        "carga_horaria_origem": 64,
        "nota_origem": 8.5,
        "ano_conclusao": 2025,
        "area_origem": "BD",
        "disciplina_destino": "Introdução a Banco de Dados",
        "ies_destino": "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Introdução a Banco de Dados"],
        "carga_horaria_destino": 60,
        "area_destino": "BD",
        "equivalente": 0,
        "motivo": "HARD NEGATIVE: Nomes idênticos no domínio, mas BD II é avançado (físico/tuning) e não substitui a base teórica (modelagem conceitual/relacional) de Introdução a BD.",
        "fonte": "N/A",
        "data_coleta": "2026-05-14"
    },
    {
        "disciplina_origem": "Sistemas Digitais EC",
        "ies_origem": "UFMT-EC",
        "credenciado_mec": 1,
        "ementa_origem":         EC_UFMT_EMENTAS["Sistemas Digitais EC"],
        "carga_horaria_origem": 64,
        "nota_origem": 9.0,
        "ano_conclusao": 2025,
        "area_origem": "HW",
        "disciplina_destino": "Sistemas Operacionais",
        "ies_destino": "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Sistemas Operacionais"],
        "carga_horaria_destino": 60,
        "area_destino": "SI",
        "equivalente": 0,
        "motivo": "HARD NEGATIVE: Ambas com 'Sistemas' no nome, mas domínios completamente diferentes (Hardware/Portas Lógicas vs Software/Gerenciamento de SO).",
        "fonte": "N/A",
        "data_coleta": "2026-05-14"
    },
    {
        "disciplina_origem": "Engenharia de Software EC",
        "ies_origem": "UFMT-EC",
        "credenciado_mec": 1,
        "ementa_origem":         EC_UFMT_EMENTAS["Introdução à Engenharia de Software EC"],
        "carga_horaria_origem": 64,
        "nota_origem": 7.0,
        "ano_conclusao": 2024,
        "area_origem": "ENG",
        "disciplina_destino": "Engenharia de Software II",
        "ies_destino": "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Engenharia de Software II"],
        "carga_horaria_destino": 60,
        "area_destino": "ENG",
        "equivalente": 0,
        "motivo": "HARD NEGATIVE: ES EC cobre introdução e metodologias, não cobre tópicos avançados de gerência, CMMI e evolução cobrados em ES II.",
        "fonte": "N/A",
        "data_coleta": "2026-05-14"
    },

    # =========================================================================
    # BLOCO 4 — UFR (Engenharia de Software) → UNEMAT
    # Fonte: PPC Engenharia de Software UFR 2023
    # =========================================================================

    {
        "disciplina_origem":     "Algoritmos e Programação",
        "ies_origem":            "UFR",
        "credenciado_mec":       1,
        "ementa_origem":         UFR_EMENTAS["Algoritmos e Programação"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.5,
        "ano_conclusao":         2024,
        "area_origem":           "PROG",
        "disciplina_destino":    "Algoritmo e Laboratório de Programação I",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Algoritmo e Laboratório de Programação I"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "Ementas equivalentes: lógica, tipos de dados, estruturas de controle "
                                 "e vetores. Carga horária (64h) compatível com UNEMAT (60h).",
        "fonte":                 "PPC UFR 2023",
    },
    {
        "disciplina_origem":     "Linguagem de Programação",
        "ies_origem":            "UFR",
        "credenciado_mec":       1,
        "ementa_origem":         UFR_EMENTAS["Linguagem de Programação"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.0,
        "ano_conclusao":         2024,
        "area_origem":           "PROG",
        "disciplina_destino":    "Algoritmo e Laboratório de Programação II",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Algoritmo e Laboratório de Programação II"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "Conteúdo compatível: ponteiros, modularização, recursividade e "
                                 "arquivos. Proporção de carga horária favorável (1.07).",
        "fonte":                 "PPC UFR 2023",
    },
    {
        "disciplina_origem":     "Estruturas de Dados",
        "ies_origem":            "UFR",
        "credenciado_mec":       1,
        "ementa_origem":         UFR_EMENTAS["Estruturas de Dados"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2024,
        "area_origem":           "PROG",
        "disciplina_destino":    "Estrutura de Dados I",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Estrutura de Dados I"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "UFR cobre listas, pilhas e filas (ED I UNEMAT) e também árvores "
                                 "e grafos (ED II UNEMAT). Carga suficiente para aproveitamento.",
        "fonte":                 "PPC UFR 2023",
    },
    {
        "disciplina_origem":     "Banco de Dados I",
        "ies_origem":            "UFR",
        "credenciado_mec":       1,
        "ementa_origem":         UFR_EMENTAS["Banco de Dados I"],
        "carga_horaria_origem":  64,
        "nota_origem":           9.0,
        "ano_conclusao":         2024,
        "area_origem":           "BD",
        "disciplina_destino":    "Introdução a Banco de Dados",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Introdução a Banco de Dados"],
        "carga_horaria_destino": 60,
        "area_destino":          "BD",
        "equivalente":           1,
        "motivo":                "Ambas tratam de modelo relacional, álgebra relacional e SQL. "
                                 "Núcleo de conteúdo idêntico.",
        "fonte":                 "PPC UFR 2023",
    },
    {
        "disciplina_origem":     "Arquitetura e Organização de Computadores",
        "ies_origem":            "UFR",
        "credenciado_mec":       1,
        "ementa_origem":         UFR_EMENTAS["Arquitetura e Organização de Computadores"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2024,
        "area_origem":           "HW",
        "disciplina_destino":    "Arquitetura e Organização de Computadores",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Arquitetura e Organização de Computadores"],
        "carga_horaria_destino": 60,
        "area_destino":          "HW",
        "equivalente":           1,
        "motivo":                "Hardware de PCs, barramentos, memórias e CPU presentes em ambas. "
                                 "UFR foca mais em PCs modernos, UNEMAT em conceitos gerais, "
                                 "mas o núcleo é equivalente.",
        "fonte":                 "PPC UFR 2023",
    },
    {
        "disciplina_origem":     "Fundamentos de Engenharia de Software",
        "ies_origem":            "UFR",
        "credenciado_mec":       1,
        "ementa_origem":         UFR_EMENTAS["Fundamentos de Engenharia de Software"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.0,
        "ano_conclusao":         2024,
        "area_origem":           "ENG",
        "disciplina_destino":    "Engenharia de Software I",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Engenharia de Software I"],
        "carga_horaria_destino": 60,
        "area_destino":          "ENG",
        "equivalente":           1,
        "motivo":                "UFR cobre ciclo de vida, requisitos e análise orientada a objetos, "
                                 "que compõem o núcleo de ES I na UNEMAT.",
        "fonte":                 "PPC UFR 2023",
    },
    {
        "disciplina_origem":     "Programação Orientada a Objetos",
        "ies_origem":            "UFR",
        "credenciado_mec":       1,
        "ementa_origem":         UFR_EMENTAS["Programação Orientada a Objetos"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.5,
        "ano_conclusao":         2024,
        "area_origem":           "PROG",
        "disciplina_destino":    "Programação Orientada a Objetos",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Programação Orientada a Objetos"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "Pilar da POO (herança, polimorfismo, encapsulamento) presente "
                                 "em ambas com cargas horárias equivalentes.",
        "fonte":                 "PPC UFR 2023",
    },
    {
        "disciplina_origem":     "Sistemas Operacionais",
        "ies_origem":            "UFR",
        "credenciado_mec":       1,
        "ementa_origem":         UFR_EMENTAS["Sistemas Operacionais"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2024,
        "area_origem":           "SI",
        "disciplina_destino":    "Sistemas Operacionais",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Sistemas Operacionais"],
        "carga_horaria_destino": 60,
        "area_destino":          "SI",
        "equivalente":           1,
        "motivo":                "Processos, memória, escalonamento e arquivos cobertos em ambas. "
                                 "UFR classificada como ENG no PPC mas ementa é SI pura.",
        "fonte":                 "PPC UFR 2023",
    },
    {
        "disciplina_origem":     "Redes de Computadores",
        "ies_origem":            "UFR",
        "credenciado_mec":       1,
        "ementa_origem":         UFR_EMENTAS["Redes de Computadores"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2024,
        "area_origem":           "SI",
        "disciplina_destino":    "Introdução à Rede de Computadores",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Introdução à Rede de Computadores"],
        "carga_horaria_destino": 60,
        "area_destino":          "SI",
        "equivalente":           1,
        "motivo":                "Modelos OSI e TCP/IP, topologias e protocolos básicos cobertos "
                                 "em ambas as ementas.",
        "fonte":                 "PPC UFR 2023",
    },
    {
        "disciplina_origem":     "Interação Humano-Computador",
        "ies_origem":            "UFR",
        "credenciado_mec":       1,
        "ementa_origem":         UFR_EMENTAS["Interação Humano-Computador"],
        "carga_horaria_origem":  64,
        "nota_origem":           9.0,
        "ano_conclusao":         2024,
        "area_origem":           "OPT",
        "disciplina_destino":    "Interação Homem e Computador",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Interação Homem e Computador"],
        "carga_horaria_destino": 60,
        "area_destino":          "SI",
        "equivalente":           1,
        "motivo":                "UFR aborda UX, design de interação e qualidade de uso, compatível "
                                 "com IHC UNEMAT.",
        "fonte":                 "PPC UFR 2023",
    },

    # =========================================================================
    # BLOCO 8 — UCB (Ciência da Computação) → UNEMAT (CC) & UFR (ES) [Positivos]
    # Fonte: PPC Ciência da Computação UCB 2023
    # =========================================================================

    {
        "disciplina_origem":     "Algoritmos e Programação Estruturada",
        "ies_origem":            "UCB",
        "credenciado_mec":       1,
        "ementa_origem":         UCB_EMENTAS["Algoritmos e Programação Estruturada"],
        "carga_horaria_origem":  160,
        "nota_origem":           8.5,
        "ano_conclusao":         2024,
        "area_origem":           "PROG",
        "disciplina_destino":    "Algoritmo e Laboratório de Programação I",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Algoritmo e Laboratório de Programação I"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "Conteúdo plenamente compatível: lógica de programação, tipos de dados, "
                                 "controle de fluxo, vetores e matrizes. Carga horária amplamente favorável "
                                 "(160h vs 60h — proporção 2.67).",
        "fonte":                 "PPC UCB 2023 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Modelagem de Banco de Dados",
        "ies_origem":            "UCB",
        "credenciado_mec":       1,
        "ementa_origem":         UCB_EMENTAS["Modelagem de Banco de Dados"],
        "carga_horaria_origem":  80,
        "nota_origem":           8.0,
        "ano_conclusao":         2024,
        "area_origem":           "BD",
        "disciplina_destino":    "Introdução a Banco de Dados",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Introdução a Banco de Dados"],
        "carga_horaria_destino": 60,
        "area_destino":          "BD",
        "equivalente":           1,
        "motivo":                "Fundamentos de banco de dados, modelo relacional e modelagem conceitual "
                                 "presentes em ambas. Carga horária favorável (80h vs 60h).",
        "fonte":                 "PPC UCB 2023 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Laboratório de Banco de Dados",
        "ies_origem":            "UCB",
        "credenciado_mec":       1,
        "ementa_origem":         UCB_EMENTAS["Laboratório de Banco de Dados"],
        "carga_horaria_origem":  80,
        "nota_origem":           8.0,
        "ano_conclusao":         2024,
        "area_origem":           "BD",
        "disciplina_destino":    "Laboratório de Banco de Dados",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Laboratório de Banco de Dados"],
        "carga_horaria_destino": 60,
        "area_destino":          "BD",
        "equivalente":           1,
        "motivo":                "Linguagem de consultas SQL, transações, otimização de consultas e "
                                 "projeto físico de banco de dados cobertos em ambas. Carga 80h vs 60h.",
        "fonte":                 "PPC UCB 2023 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Arquitetura de Computadores",
        "ies_origem":            "UCB",
        "credenciado_mec":       1,
        "ementa_origem":         UCB_EMENTAS["Arquitetura de Computadores"],
        "carga_horaria_origem":  80,
        "nota_origem":           7.5,
        "ano_conclusao":         2024,
        "area_origem":           "HW",
        "disciplina_destino":    "Arquitetura e Organização de Computadores",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Arquitetura e Organização de Computadores"],
        "carga_horaria_destino": 60,
        "area_destino":          "HW",
        "equivalente":           1,
        "motivo":                "Disciplina unificada que cobre hierarquia de memórias, CPU, barramentos, "
                                 "E/S, pipeline, RISC/CISC e multiprocessamento. Cobre integralmente o "
                                 "escopo exigido na UNEMAT com carga favorável (80h vs 60h).",
        "fonte":                 "PPC UCB 2023 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Programação de APP",
        "ies_origem":            "UCB",
        "credenciado_mec":       1,
        "ementa_origem":         UCB_EMENTAS["Programação de APP"],
        "carga_horaria_origem":  80,
        "nota_origem":           8.5,
        "ano_conclusao":         2024,
        "area_origem":           "PROG",
        "disciplina_destino":    "Desenvolvimento de Software para Dispositivos Móveis",
        "ies_destino":           "UFR",
        "ementa_destino":        UFR_EMENTAS["Desenvolvimento de Software para Dispositivos Móveis"],
        "carga_horaria_destino": 64,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "Desenvolvimento prático para dispositivos móveis, ciclo de vida de "
                                 "aplicações, interfaces e persistência presentes em ambas. Carga 80h vs 64h.",
        "fonte":                 "PPC UCB 2023 / PPC UFR 2023",
    },

    # =========================================================================
    # BLOCO 9 — INTER-IES: UFMT, UFR & UNEMAT [Novas Disciplinas Positivas]
    # =========================================================================

    {
        "disciplina_origem":     "Conceitos de Linguagens de Programação",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Conceitos de Linguagens de Programação"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2024,
        "area_origem":           "PROG",
        "disciplina_destino":    "Linguagens de Programação",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Linguagens de Programação"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "Paradigmas de programação (estruturado, OO, funcional, lógico), "
                                 "teoria e tipos de dados, sintaxe e semântica cobertos em ambas. Carga 64h vs 60h.",
        "fonte":                 "PPC UFMT CC 2024 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Conceitos de Linguagens de Programação",
        "ies_origem":            "UFR",
        "credenciado_mec":       1,
        "ementa_origem":         UFR_EMENTAS["Conceitos de Linguagens de Programação"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.0,
        "ano_conclusao":         2024,
        "area_origem":           "PROG",
        "disciplina_destino":    "Linguagens de Programação",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Linguagens de Programação"],
        "carga_horaria_destino": 60,
        "area_destino":          "PROG",
        "equivalente":           1,
        "motivo":                "Principais paradigmas de linguagens (imperativo, funcional, lógico, OO), "
                                 "estruturas de controle e teoria de tipos presentes em ambas. Carga 64h vs 60h.",
        "fonte":                 "PPC UFR 2023 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Gestão de Projetos de Software",
        "ies_origem":            "UFR",
        "credenciado_mec":       1,
        "ementa_origem":         UFR_EMENTAS["Gestão de Projetos de Software"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.5,
        "ano_conclusao":         2024,
        "area_origem":           "ENG",
        "disciplina_destino":    "Gerenciamento de Projetos de Software",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Gerenciamento de Projetos de Software"],
        "carga_horaria_destino": 60,
        "area_destino":          "ENG",
        "equivalente":           1,
        "motivo":                "Ciclo de vida de projetos, áreas do Guia PMBOK, planejamento, estimativas "
                                 "e controle de projetos de software cobertos em ambas. Carga 64h vs 60h.",
        "fonte":                 "PPC UFR 2023 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Ciência de Dados",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Ciência de Dados"],
        "carga_horaria_origem":  64,
        "nota_origem":           8.0,
        "ano_conclusao":         2024,
        "area_origem":           "IA",
        "disciplina_destino":    "Ciência de Dados",
        "ies_destino":           "UFR",
        "ementa_destino":        UFR_EMENTAS["Ciência de Dados"],
        "carga_horaria_destino": 64,
        "area_destino":          "IA",
        "equivalente":           1,
        "motivo":                "Aquisição, limpeza, pré-processamento, visualização de dados e técnicas "
                                 "de aprendizado de máquina compartilhados em ambas com mesma carga horária (64h).",
        "fonte":                 "PPC UFMT CC 2024 / PPC UFR 2023",
    },
    {
        "disciplina_origem":     "Análise e Projeto de Sistemas",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Análise e Projeto de Sistemas"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2024,
        "area_origem":           "ENG",
        "disciplina_destino":    "Análise e Projeto de Software",
        "ies_destino":           "UFR",
        "ementa_destino":        UFR_EMENTAS["Análise e Projeto de Software"],
        "carga_horaria_destino": 64,
        "area_destino":          "ENG",
        "equivalente":           1,
        "motivo":                "Engenharia de requisitos, análise orientada a objetos com UML e padrões "
                                 "de projeto presentes em ambas as ementas com carga horária idêntica (64h).",
        "fonte":                 "PPC UFMT CC 2024 / PPC UFR 2023",
    },
    {
        "disciplina_origem":     "Lógica Digital e Circuitos",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Lógica Digital e Circuitos"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.0,
        "ano_conclusao":         2024,
        "area_origem":           "HW",
        "disciplina_destino":    "Sistemas Digitais",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Sistemas Digitais"],
        "carga_horaria_destino": 60,
        "area_destino":          "HW",
        "equivalente":           1,
        "motivo":                "Portas lógicas, circuitos combinacionais, circuitos sequenciais (flip-flops, "
                                 "registradores, contadores) e álgebra booleana cobertos em ambas. Carga 64h vs 60h.",
        "fonte":                 "PPC UFMT CC 2024 / PPC UNEMAT 2022",
    },

    # =========================================================================
    # BLOCO 10 — NOVOS CASOS LIMÍTROFES E NÃO-EQUIVALÊNCIAS [Hard Negatives]
    # Pares com nomes parecidos ou mesma área mas conteúdos técnicos divergentes
    # =========================================================================

    {
        "disciplina_origem":     "Laboratório de Redes de Computadores",
        "ies_origem":            "UCB",
        "credenciado_mec":       1,
        "ementa_origem":         UCB_EMENTAS["Laboratório de Redes de Computadores"],
        "carga_horaria_origem":  80,
        "nota_origem":           7.5,
        "ano_conclusao":         2024,
        "area_origem":           "SI",
        "disciplina_destino":    "Laboratório de Redes de Computadores",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Laboratório de Redes de Computadores"],
        "carga_horaria_destino": 60,
        "area_destino":          "SI",
        "equivalente":           0,
        "motivo":                "HARD NEGATIVE (nomes idênticos, conteúdos diferentes): UCB trata camadas "
                                 "física, enlace, transporte (TCP/UDP) e aplicação da pilha de protocolos. "
                                 "UNEMAT trata administração de servidores e SOs de rede (Windows Server, "
                                 "Debian, Active Directory, DHCP, DNS, SSH e Firewall).",
        "fonte":                 "PPC UCB 2023 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Desenvolvimento Front-End",
        "ies_origem":            "UCB",
        "credenciado_mec":       1,
        "ementa_origem":         UCB_EMENTAS["Desenvolvimento Front-End"],
        "carga_horaria_origem":  80,
        "nota_origem":           8.0,
        "ano_conclusao":         2024,
        "area_origem":           "PROG",
        "disciplina_destino":    "Programação Web I",
        "ies_destino":           "UFR",
        "ementa_destino":        UFR_EMENTAS["Programação Web I"],
        "carga_horaria_destino": 64,
        "area_destino":          "PROG",
        "equivalente":           0,
        "motivo":                "HARD NEGATIVE (mesma área Web, papéis opostos): UCB trata client-side "
                                 "(HTML5, CSS3, responsividade e frameworks front-end). UFR trata "
                                 "server-side (servidores web, conectividade com banco de dados, geração "
                                 "de páginas dinâmicas e HTTP).",
        "fonte":                 "PPC UCB 2023 / PPC UFR 2023",
    },
    {
        "disciplina_origem":     "Sistemas Computacionais",
        "ies_origem":            "UCB",
        "credenciado_mec":       1,
        "ementa_origem":         UCB_EMENTAS["Sistemas Computacionais"],
        "carga_horaria_origem":  80,
        "nota_origem":           7.0,
        "ano_conclusao":         2024,
        "area_origem":           "HW",
        "disciplina_destino":    "Sistemas Operacionais",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Sistemas Operacionais"],
        "carga_horaria_destino": 60,
        "area_destino":          "SI",
        "equivalente":           0,
        "motivo":                "HARD NEGATIVE: UCB Sistemas Computacionais trata representação numérica "
                                 "(ponto fixo/flutuante, complemento a 2) e álgebra booleana. UNEMAT Sistemas "
                                 "Operacionais trata gerência de processos, escalonamento, memória virtual e arquivos.",
        "fonte":                 "PPC UCB 2023 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Serviços Computacionais em Nuvem",
        "ies_origem":            "UCB",
        "credenciado_mec":       1,
        "ementa_origem":         UCB_EMENTAS["Serviços Computacionais em Nuvem"],
        "carga_horaria_origem":  80,
        "nota_origem":           8.0,
        "ano_conclusao":         2024,
        "area_origem":           "SI",
        "disciplina_destino":    "Sistemas Distribuídos",
        "ies_destino":           "UNEMAT",
        "ementa_destino":        UNEMAT_EMENTAS["Sistemas Distribuídos"],
        "carga_horaria_destino": 60,
        "area_destino":          "SI",
        "equivalente":           0,
        "motivo":                "HARD NEGATIVE: UCB foca em modelos comerciais de computação em nuvem (IaaS, "
                                 "PaaS, SaaS) e virtualização. UNEMAT foca em fundamentos teóricos de concorrência, "
                                 "exclusão mútua distribuída, RPC e tolerância a falhas.",
        "fonte":                 "PPC UCB 2023 / PPC UNEMAT 2022",
    },
    {
        "disciplina_origem":     "Segurança de Redes",
        "ies_origem":            "UFMT",
        "credenciado_mec":       1,
        "ementa_origem":         UFMT_EMENTAS["Segurança de Redes"],
        "carga_horaria_origem":  64,
        "nota_origem":           7.5,
        "ano_conclusao":         2024,
        "area_origem":           "SI",
        "disciplina_destino":    "Auditoria e Segurança em Sistemas de Informação",
        "ies_destino":           "UFR",
        "ementa_destino":        UFR_EMENTAS["Auditoria e Segurança em Sistemas de Informação"],
        "carga_horaria_destino": 64,
        "area_destino":          "SI",
        "equivalente":           0,
        "motivo":                "HARD NEGATIVE: UFMT trata de segurança técnica e infraestrutura de redes "
                                 "(TCP/IP, firewalls, IDS, criptografia). UFR trata de auditoria gerencial, "
                                 "políticas corporativas de segurança e governança de conformidade.",
        "fonte":                 "PPC UFMT CC 2024 / PPC UFR 2023",
    },
]