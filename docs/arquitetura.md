# Arquitetura do Sistema de Covalidação de Disciplinas

## Fase 1: Fundação e Baseline NLP (TF-IDF)

### 1. Visão Geral
O sistema de covalidação atua como um suporte híbrido à decisão (Human-in-the-Loop) para a validação de ementas curriculares entre a UNEMAT e outras IES (como a UFMT). A árvore de decisão avalia a similaridade das ementas classificando-as em três zonas:
- **Aprovação Automática (1):** Casos de similaridade técnica altíssima.
- **Análise Manual (-1):** Zona de incerteza (necessita revisão do Coordenador).
- **Reprovação Automática (0):** Casos com divergência temática evidente.

### 2. Parâmetros do NLP (TF-IDF)
Na primeira fase, estabelecemos um modelo de linguagem baseline robusto utilizando `TfidfVectorizer` (scikit-learn) com as seguintes calibrações de engenharia de atributos:
- **Corpus Global:** Construído a partir de 87 ementas únicas (UNEMAT + IES externas), permitindo uma ponderação IDF realista em todo o espectro do Bacharelado em Ciência da Computação.
- **Vocabulário Expansivo:** Configuração de retenção máxima de termos (`min_df=1`) e inclusão de bigramas (`ngram_range=(1, 2)`). Essa técnica estendeu o vocabulário de 592 para 2552 n-gramas técnicos.
- **Pré-processamento:** Remoção de acentuação antes da tokenização (`strip_accents="unicode"`) acompanhada de uma lista de Stopwords customizada e limpa.

### 3. Calibração Empírica e Thresholds (Curva ROC)
O dataset de teste possui 72 pares rotulados manualmente. Avaliou-se o desempenho do TF-IDF através de similaridade cosseno, obtendo uma **AUC-ROC de 0.8604**. 
Como a similaridade cosseno em textos curtos com vasto vocabulário tende a achatar os scores (média dos equivalentes: 0.2433), as zonas da Árvore de Decisão foram calibradas empiricamente:
- **Limiar Inferior (`thresh_baixo = 0.067`):** Determinado matematicamente pelo Índice de Youden. Qualquer par com score inferior é rejeitado automaticamente. Casos ligeiramente acima caem para "Análise Manual", o que resolveu o problema de Falsos Negativos (ex: *Algoritmos I* não sendo reprovada automaticamente em relação a *Alg. Lab. Prog. I*).
- **Limiar Superior (`thresh_alto = 0.55`):** Posicionado logo acima do score máximo observado entre disciplinas não equivalentes (0.5329). Isso blinda o sistema contra falsos positivos automáticos.

### 4. Limitações e Justificativa para a Fase 2 (Gate)
O modelo TF-IDF possui uma limitação inerente: é focado apenas na *frequência léxica*, não possuindo compreensão semântica latente (não entende, por exemplo, que o termo "tipos de dados" remete ao mesmo contexto que "variáveis"). 
Por esse motivo, pares equivalentes que utilizam vocabulários sinônimos continuam parando na zona de "Análise Manual". 
Para suprimir essa deficiência e aumentar a autonomia de "Aprovação Automática", a **Fase 2** propõe a evolução do motor NLP para o uso de modelos de linguagem pré-treinados em português (como o **BERTimbau**), reaproveitando todo o pipeline e a estrutura de decisão consolidados nesta fase.
