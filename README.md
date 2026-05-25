# Cryptographic Hash Bloom Filter Benchmark

Mini-projeto em Python para estudar o comportamento de um **Filtro de Bloom**
sob diferentes estratégias de hashing. O projeto nasceu de um notebook de
análise e separa a implementação reutilizável, a execução experimental e a
geração de gráficos em módulos simples.

O notebook original permanece em
[`notebooks/bloom-filter.ipynb`](notebooks/bloom-filter.ipynb) como registro da
análise inicial. Os resultados CSV e as figuras deste projeto são gerados
somente durante uma execução local do benchmark.

## Objetivo

Comparar custo de inserção, custo de consulta e taxa de falsos positivos de um
Filtro de Bloom usando três estratégias de hash:

- `md5_sha1`: combina digests MD5 e SHA-1 para produzir cada índice.
- `xxhash`: usa `XXH3-64` com sementes diferentes, priorizando velocidade.
- `ripemd160`: usa RIPEMD-160 com *double hashing* para derivar os índices.

MD5 e SHA-1 aparecem aqui como parte do experimento comparativo, não como
recomendação para novos mecanismos de segurança.

## O Que É Um Filtro De Bloom

Um Filtro de Bloom é uma estrutura probabilística de pertencimento. Ao inserir
um elemento, `k` funções de hash selecionam posições em um vetor de `m` bits.
Uma consulta verifica essas mesmas posições:

- se alguma posição estiver desligada, o elemento certamente não foi inserido;
- se todas estiverem ligadas, o elemento possivelmente foi inserido.

Assim, não há falsos negativos para uma configuração consistente, mas podem
existir falsos positivos. A probabilidade teórica usual é:

```text
p = (1 - exp(-k * n / m)) ** k
```

onde `n` é o número de itens inseridos, `m` é o tamanho do filtro e `k` é o
número de índices produzidos por item.

## Estrutura

```text
notebooks/bloom-filter.ipynb       notebook original
scripts/run_benchmark.py           interface de execução
src/bloom_benchmark/bloom_filter.py
src/bloom_benchmark/hash_strategies.py
src/bloom_benchmark/experiments.py
src/bloom_benchmark/metrics.py
src/bloom_benchmark/plots.py
results/                            CSVs medidos em execução
figures/                            gráficos medidos em execução
```

## Instalação

Crie um ambiente virtual e instale as dependências:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Como Executar

O benchmark completo segue os parâmetros centrais usados no notebook:
`m = 2**26`, `k` em `{4, 8}`, volumes de `100_000`, `1_000_000` e
`10_000_000` elementos, três estratégias de hash e `10_000` consultas
negativas por configuração.

```bash
python scripts/run_benchmark.py
```

Essa execução pode levar vários minutos, especialmente nas configurações
maiores. Para validar instalação e fluxo de geração rapidamente:

```bash
python scripts/run_benchmark.py --quick
```

O modo rápido usa volumes e filtro reduzidos; seus resultados não devem ser
interpretados como substitutos do experimento completo. O número de consultas
negativas também pode ser alterado explicitamente:

```bash
python scripts/run_benchmark.py --quick --negative-queries 5000
```

## Saídas E Métricas

O script salva `results/benchmark_full.csv` ou `results/benchmark_quick.csv`,
conforme o modo usado, e gera imagens PNG em `figures/`.

Cada linha do CSV registra:

- configuração: estratégia, `n`, `m`, `k` e número de consultas negativas;
- desempenho: tempo total e tempo médio de inserção e de consulta;
- qualidade: falsos positivos e taxas empírica e teórica;
- ocupação: fração de bits marcados no filtro após as inserções.

Os gráficos comparam tempo total de inserção, tempo médio por inserção e taxa
de falsos positivos observada contra a previsão teórica.

## Interpretação Esperada

O projeto não inclui resultados pré-calculados. A interpretação deve partir do
CSV produzido no ambiente em que o script for executado.

Em geral, espera-se que uma estratégia não criptográfica otimizada para
velocidade, como `xxhash`, tenha menor custo computacional que hashes
criptográficos. Espera-se também que aumentar `k` altere simultaneamente o
tempo por operação e a taxa de falsos positivos: para `m` e `n` fixos, existe
um intervalo adequado para `k`, e valores excessivos podem aumentar a
saturação do filtro.

A taxa empírica deve ser comparada com a taxa teórica com cautela, pois uma
quantidade finita de consultas produz variação amostral.

## Limitações

- O conjunto de entradas é determinístico e formado por strings numéricas.
- O benchmark mede uma única execução por configuração; não calcula intervalos
  de confiança nem controla ruído do sistema operacional.
- `numpy` armazena o vetor booleano de maneira conveniente para estudo, mas a
  representação não é necessariamente a mais compacta para produção.
- MD5 e SHA-1 não devem ser adotados como primitivas modernas de segurança.
- Os resultados medem esta implementação Python e suas dependências; não
  generalizam automaticamente para sistemas distribuídos ou implementações
  compiladas.
