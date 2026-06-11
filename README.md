\# F1 Analytics Engineering \& BI



Projeto de ponta a ponta (E2E) para extração, transformação e visualização de dados da Fórmula 1. 



\## 📂 Arquitetura do Projeto

A estrutura segue o padrão de engenharia de dados, separando o processamento do armazenamento e da entrega:



\- `ETL/`: Scripts Python responsáveis pela extração (API Ergast) e transformações.

\- `Databases/`: Armazenamento persistente (SQLite) contendo as tabelas estruturadas (Star Schema).

\- `BI/`: Dashboards e relatórios desenvolvidos no Power BI (.pbix).



\## 🛠️ Stack Tecnológica

\* \*\*Linguagem:\*\* Python 3.x

\* \*\*Processamento:\*\* Pandas

\* \*\*Banco de Dados:\*\* SQLite

\* \*\*BI:\*\* Power BI



\## 🚀 Como Rodar

1\. \*\*Ambiente:\*\* Instale as dependências: `pip install pandas requests`

2\. \*\*Extração:\*\* Execute `python ETL/main.py` para alimentar o banco de dados.

3\. \*\*Dashboard:\*\* Abra o ficheiro dentro da pasta `BI/` no Power BI Desktop e aponte para `Databases/f1\_dados.db`.



\---

\*Projeto mantido como um laboratório de engenharia de dados.\*



