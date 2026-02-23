<h1>⚡ Radiografia da Volatilidade Energética do SIN (2000-2026)</h1>

<h3><strong>ETL Out-of-Core, Prevenção de Data Leakage e Machine Learning</strong></h3>

<h4><em>Como a geração solar distribuída alterou a previsibilidade da rede elétrica brasileira e a precificação no Mercado Livre</em></h4>

<hr>

<h2>📘 1. Sobre o Projeto</h2>

<p>Este projeto constrói um motor preditivo analisando <strong>décadas de dados e milhões de registros</strong> de carga de energia, utilizando dados abertos do <strong>Operador Nacional do Sistema Elétrico (ONS)</strong> entre <strong>2000 e 2026</strong>.[1]</p>

<p>O objetivo principal é solucionar e investigar:</p>
<ul>
  <li>O impacto da micro e minigeração distribuída (MMGD) no comportamento da rede.[1]</li>
  <li>A projeção de volatilidade para antecipar o Preço de Liquidação das Diferenças (PLD) em mesas de operação (Trading).[2]</li>
  <li>A eliminação de gargalos de memória (RAM) no processamento de bases de dados massivas.[3]</li>
  <li>A blindagem da modelagem estatística contra o vazamento de dados temporais (<em>Data Leakage</em>).[4]</li>
</ul>

<hr>

<h2>🛠️ 2. Stack Tecnológico</h2>

<p><strong>Linguagem & Infraestrutura:</strong></p>
<ul>
  <li>Python <strong>3.10+</strong> (Gerenciamento determinístico via <code>uv</code>)</li>
</ul>

<p><strong>Processamento Analítico (OLAP) & Memória:</strong></p>
<ul>
  <li>DuckDB (Motor colunar embarcado em C++ para queries in-loco) [3]</li>
  <li>Polars (Engenharia multi-threaded em Rust com <em>Lazy Evaluation</em>) [5]</li>
</ul>

<p><strong>Machine Learning & Validação:</strong></p>
<ul>
  <li>XGBoost (Extreme Gradient Boosting)</li>
  <li>Scikit-Learn (Validação Cruzada Expansiva via <code>TimeSeriesSplit</code>)</li>
</ul>

<p><strong>Visualização:</strong></p>
<ul>
  <li>Jupyter Notebook (Isolado da arquitetura produtiva, focado em Storytelling executivo)</li>
</ul>

<hr>

<h2>🔄 3. O Pipeline de Dados (Engenharia)</h2>

<h3><strong>📥 Coleta Logística</strong></h3>
<ul>
  <li>Ingestão de múltiplos arquivos Parquet particionados por ano diretamente do portal do ONS.</li>
  <li>Uso de fluxos de rede (<em>streams</em>) e <em>Context Managers</em> para prevenir <em>Out-Of-Memory</em> (OOM).</li>
</ul>

<h3><strong>💾 Processamento Out-of-Core (DuckDB)</strong></h3>
<ul>
  <li>Leitura massiva de diretórios via <em>globbing</em> (<code>*.parquet</code>).</li>
  <li>Transformação colunar direta em disco (NVMe), unificando os dados sob um teto pragmático de 4GB de consumo de RAM.[6]</li>
</ul>

<h3><strong>🧹 ETL – Tratamento e Features (Polars)</strong></h3>
<ul>
  <li><em>Type Casting</em> rigoroso com Polars para contornar a Deriva de Esquema (<em>Schema Drift</em>) e dados de origem corrompidos.</li>
  <li>Criação de tensores temporais isolados por subsistema (<em>Lags</em> de 1, 2 e 7 dias) usando a função <code>.shift()</code>.</li>
</ul>

<h3><strong>🧠 Modelagem Matemática e Validação</strong></h3>
<ul>
  <li>Treinamento com estimador XGBoost.</li>
  <li>Prevenção absoluta de <em>Data Leakage</em>, garantindo que a matriz de janelas obedeça estritamente à direcionalidade do tempo no <em>backtesting</em>.</li>
</ul>

<hr>

<h2>🔎 4. Principais Insights (Análise e Negócios)</h2>

<h3><strong>📉 O Paradigma da Geração Solar (MMGD)</strong></h3>
<ul>
  <li>A partir de abril de 2023, a metodologia do ONS passou a embutir a estimativa de painéis solares na carga da rede.[1]</li>
  <li>Essa quebra estrutural cegou os modelos clássicos, inserindo ruído meteorológico de alta frequência no Sistema Interligado Nacional.</li>
</ul>

<h3><strong>💥 O Risco do Vazamento Temporal</strong></h3>
<ul>
  <li>Modelos de séries temporais não podem usar validação cruzada aleatória, pois janelas incorretas vazam o futuro para o passado.[4]</li>
  <li>A variância detectada nas últimas dobras (<em>Folds</em>) de validação reflete o impacto real da instabilidade operacional do mercado elétrico.</li>
</ul>

<h3><strong>🎯 Vantagem Competitiva em Trading</strong></h3>
<ul>
  <li>A arquitetura consolidou um <strong>MAPE (Erro Percentual Absoluto Médio) de apenas 5,29%</strong>.</li>
  <li>Esse grau de precisão permite que comercializadoras de energia antecipem oscilações de curto prazo, convertendo acurácia técnica em margem de lucro líquido no Ambiente de Contratação Livre (ACL).[2]</li>
</ul>

<hr>

<h2>▶️ 5. Como Reproduzir este Projeto</h2>

<h3><strong>1️⃣ Clone o repositório e execute a esteira</strong></h3>

<pre><code class="language-bash">git clone https://github.com/Alexsoaresdossantos/ons_energy_volatility.git
cd ons_energy_volatility

# Processamento massivo
uv run python -m src.processing

# Treinamento e validação preditiva
uv run python -m src.model
</code></pre>
