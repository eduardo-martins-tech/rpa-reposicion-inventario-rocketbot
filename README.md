# 🤖 RPA – Reposição de Estoque com Rocketbot

Automação de ponta a ponta do processo de reposição de estoque de uma livraria fictícia, desenvolvida com **Rocketbot** e projeto da certificação **BBRE 3 (Bot Builder Rocketbot Expert – Nível 3)**.

O robô identifica livros abaixo do estoque mínimo, pesquisa o preço de mercado na web, compara com o catálogo do fornecedor recebido via FTP, lança os pedidos num sistema legado de console, registra tudo em banco de dados e envia um relatório por e-mail — executado pelo **Rocketbot Orchestrator**.

> 🇪🇸 *Proyecto desarrollado en español (robots, variables y mensajes). Resumen en español al final.*

<!-- Substituir pelo GIF do robô em execução -->
<!-- ![Robô em execução](docs/demo.gif) -->

<!-- Depois da aprovação: selo da certificação -->
<!-- ![BBRE 3](docs/badge_bbre3.png) -->

---

## 🏢 Problema de negócio

Na reposição manual, um analista precisa conferir a planilha de estoque, consultar preços, abrir o catálogo do fornecedor, digitar cada pedido num sistema antigo e reportar o resultado. É um processo repetitivo, sujeito a erro de digitação e sem rastreabilidade.

O robô executa o fluxo completo, aplica regras de compra consistentes e deixa cada decisão registrada.

> Este projeto conversa com o [retail-demand-forecasting](https://github.com/eduardo-martins-tech/retail-demand-forecasting): lá a demanda é **prevista** com Machine Learning; aqui a reposição é **executada** com RPA.

## 🔄 Fluxo da automação

```mermaid
flowchart TD
    M[MainLibreria<br/>executado pelo ROC] --> A[1. inicializacion<br/>Configuracion.ini + SQLite]
    A --> B[2. leer_inventario_excel<br/>Excel]
    B --> C[3. descargar_xml_ftp<br/>FTP + XML]
    C --> D[4. buscar_precios_web<br/>Web + JavaScript]
    D --> E[5. calcular_pedidos<br/>Python]
    E --> F[6. ingresar_pedidos_legado<br/>Legacy: teclado + portapapeles]
    F -. chama a cada tela .-> F2[esperar_pantalla<br/>Ctrl+A, Ctrl+C + While]
    F --> G[7. generar_reporte<br/>Excel]
    G --> H[8. enviar_correo<br/>Email]
    M -. erro em qualquer etapa .-> X[try/catch: log ERROR + alerta por e-mail]
```

## 🧠 Regras de negócio

| Situação | Decisão |
| --- | --- |
| Estoque ≥ mínimo | Nada a fazer |
| Preço do fornecedor até 5% acima do preço web | `COMPRAR` — pedido lançado no sistema legado |
| Preço do fornecedor mais de 5% acima | `REVISAR_PRECIO` — vai para análise no relatório |
| Livro fora do catálogo do fornecedor | `SIN_PROVEEDOR` — vai para análise no relatório |

Quantidade pedida = estoque máximo − estoque atual. A tolerância de preço fica no `Configuracion.ini`.

## 🛠️ Tecnologias e requisitos BBRE 3

| Requisito | Como aparece no projeto |
| --- | --- |
| Web | Navegação no catálogo [books.toscrape.com](https://books.toscrape.com) (site feito para automação) |
| JavaScript | Extração de título, preço e disponibilidade direto do DOM |
| Excel | Leitura do inventário e geração do relatório |
| FTP | Download do catálogo do fornecedor (FileZilla Server) |
| XML | Leitura do catálogo do fornecedor |
| Legacy | Operação de um sistema de console só com teclado, área de transferência e While — sem reconhecimento de imagem. O mini-robô `esperar_pantalla` copia a tela até achar a tela esperada |
| Python | Regras de compra, montagem de SQL e leitura das telas do legado |
| Banco de dados | SQLite com preços, pedidos e log de execução |
| Email | Relatório final e alerta de erro |
| Orchestrator | Execução pelo Rocketbot Orchestrator Center (ROC) |

## 🧩 Boas práticas aplicadas

- Robô principal + 8 sub-robôs com responsabilidade única, mais o mini-robô reutilizável `esperar_pantalla` (10 robôs no total)
- **Reexecução segura:** cada pedido é marcado no banco logo após ser gravado no legado; rodar de novo no mesmo dia não duplica pedidos (`YA_INGRESADO`)
- Validação de comandos que falham sem gerar erro (FTP, página web, tela do legado), com mensagem de erro específica
- Configuração externa (`.ini`), sem caminhos ou parâmetros fixos no fluxo
- Credenciais fora do código (variável do tipo password)
- `try/catch` centralizado com alerta por e-mail
- Log de execução no banco, com identificador por execução
- Descrição em todos os comandos

## 🗂️ Estrutura do repositório

```
├── robots/          exports .json de cada robô do Rocketbot
├── scripts/
│   ├── python/      códigos dos comandos "Execute Python script"
│   └── javascript/  código do comando "Execute JS"
├── legado/          SISLIB, o sistema legado de console (Python)
├── base_datos/      crear_base.sql
├── datos/           inventario.xlsx e proveedor.xml de exemplo
├── config/          Configuracion.example.ini
└── docs/            arquitetura, prints e vídeo
```

## ⚙️ Como executar

1. Instale o Rocketbot Studio e importe os robôs da pasta `robots/`.
2. Copie o projeto para `C:\robots\MainLibreria\`.
3. Renomeie `config/Configuracion.example.ini` para `Configuracion.ini` e preencha os seus dados.
4. Gere o sistema legado com `legado/generar_exe.bat`.
5. Configure o FileZilla Server com a pasta `Ftp_proveedor/` como raiz.
6. No Windows, defina o terminal padrão como **Host de Console do Windows** (necessário para o Ctrl+A do legado).
7. Execute o `MainLibreria` pelo Rocketbot ou pelo Orchestrator.

## 📊 Resultado com os dados de exemplo

8 livros abaixo do mínimo → 6 pedidos lançados no sistema legado, 1 para revisão de preço e 1 sem fornecedor, com relatório em Excel enviado por e-mail.

<!-- Inserir prints: tabela pedidos, relatório Excel, e-mail recebido -->

## 🚀 Status

🚧 Em desenvolvimento — projeto de certificação Rocketbot BBRE 3.

## 🇪🇸 Resumen en español

Robot de reposición de inventario de una librería ficticia, desarrollado en Rocketbot para la certificación BBRE 3. Integra Web, JavaScript, Excel, FTP, XML, sistema legado (sin imágenes), Python, SQLite, correo y Orchestrator, con arquitectura de robot principal y sub-robots, configuración externa y manejo de errores centralizado.

## 👤 Autor

**Eduardo Martins**
Data Science | Automação | Dados | Desenvolvimento

[LinkedIn](https://www.linkedin.com/in/eduardo-martins-72a46b267/) · [GitHub](https://github.com/eduardo-martins-tech)
