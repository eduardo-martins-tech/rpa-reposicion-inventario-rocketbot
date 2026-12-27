# 🤖 RPA – Reposição de Estoque com Rocketbot

Automação de ponta a ponta do processo de reposição de estoque de uma livraria fictícia, desenvolvida com **Rocketbot** e projeto aprovado na certificação **BBRE 3 (Bot Builder Rocketbot Expert – Nível 3)**.

[![Certificação](https://img.shields.io/badge/Rocketbot-BBRE%203%20certificado-c8102e)](https://certificate.rocketbot.co/validate/?token=fee75ba6-08d1-f0ca-6f1a-2501f38c6862) ![Status](https://img.shields.io/badge/status-conclu%C3%ADdo-2e7d32)

O robô identifica livros abaixo do estoque mínimo, pesquisa o preço de mercado na web, compara com o catálogo do fornecedor recebido via FTP, lança os pedidos num sistema legado de console, registra tudo em banco de dados e envia um relatório por e-mail — executado pelo **Rocketbot Orchestrator**.

> 🇪🇸 *Proyecto desarrollado en español (robots, variables y mensajes). Resumen en español al final.*

<!-- Substituir pelo GIF do robô em execução -->
<!-- ![Robô em execução](docs/demo.gif) -->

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
    M -. erro em qualquer etapa .-> X[Catch do Main: log + enviar_alerta<br/>e-mail com o motivo do erro]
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
| Excel | Leitura do inventário e geração do relatório a partir de uma planilha modelo |
| FTP | Download do catálogo do fornecedor (FileZilla Server) |
| XML | Leitura do catálogo do fornecedor |
| Legacy | Operação de um sistema de console só com teclado, área de transferência e While — sem reconhecimento de imagem. O mini-robô `esperar_pantalla` copia a tela até achar a tela esperada |
| Python | Regras de compra, montagem de SQL e leitura das telas do legado |
| Banco de dados | SQLite com preços, pedidos e log de execução |
| Email | Relatório final com o Excel anexo e alerta automático quando o processo falha |
| Orchestrator | Execução pelo Rocketbot Orchestrator Center (ROC) |

## 🧩 Boas práticas aplicadas

- Robô principal + 8 sub-robôs com responsabilidade única, mais dois mini-robôs reutilizáveis: `esperar_pantalla` e `enviar_alerta` (11 robôs no total)
- **Reexecução segura:** cada pedido é marcado no banco logo após ser gravado no legado; rodar de novo no mesmo dia não duplica pedidos (`YA_INGRESADO`)
- Validação de todos os comandos que retornam resultado, sempre com um IF logo em seguida e mensagem de erro específica: conexão com o banco (arquivo existe + conexão aberta), abertura do Excel (resultado do "Abrir sin alertas"), conexão FTP, carregamento da página web e tela do legado
- Validação do guardado do relatório: o robô reabre o arquivo salvo e confere a última linha escrita
- Configuração externa (`.ini`), sem caminhos ou parâmetros fixos no fluxo
- Credenciais fora do código (variável do tipo password)
- `try/catch` em cada robô e tratamento centralizado no Main: qualquer falha dispara um e-mail de alerta com o motivo exato
- Validação de escrita no banco: o módulo SQLite falha em silêncio, então o robô lê de volta o registro e para se nada foi gravado
- Layout do relatório separado do robô (planilha modelo em `datos/plantilla_reporte.xlsx`)
- Log de execução no banco, com identificador por execução
- Excel fechado por completo ao final de cada uso (sem processos acumulados em execuções seguidas)
- Descrição em todos os comandos

## 🗂️ Estrutura do repositório

```
├── robots/          exports .json de cada robô do Rocketbot
├── scripts/
│   ├── python/      códigos dos comandos "Execute Python script"
│   └── javascript/  código do comando "Execute JS"
├── legado/          SISLIB, o sistema legado de console (Python)
├── base_datos/      crear_base.sql
├── datos/           inventario.xlsx, proveedor.xml e plantilla_reporte.xlsx
└── config/          Configuracion.example.ini
```

## ⚙️ Como executar

1. Instale o Rocketbot Studio e importe os robôs da pasta `robots/`.
2. Copie o projeto para `C:\robots\MainLibreria\`.
3. Renomeie `config/Configuracion.example.ini` para `Configuracion.ini` e preencha os seus dados. A senha de app do e-mail vai na variável `correo_clave` (tipo password) do `MainLibreria`, nunca no `.ini`.
4. Gere o sistema legado com `legado/generar_exe.bat`.
5. Configure o FileZilla Server com a pasta `Ftp_proveedor/` como raiz.
6. No Windows, defina o terminal padrão como **Host de Console do Windows** (necessário para o Ctrl+A do legado).
7. Execute o `MainLibreria` pelo Rocketbot ou pelo Orchestrator. Pelo ROC, o robô roda a partir de uma cópia do `robot.db`; o `inicializacion` localiza a pasta do projeto em `C:\robots\MainLibreria` quando não encontra o `.ini` na pasta da cópia.

## 📊 Resultado com os dados de exemplo

8 livros abaixo do mínimo → 6 pedidos lançados no sistema legado (total GBP 2.858,53), 1 para revisão de preço e 1 sem fornecedor, com relatório em Excel enviado por e-mail.

Testes de erro realizados: servidor FTP fora do ar, página web que não carrega, tela do legado não encontrada, banco de dados inexistente, banco sem gravar, inventário inexistente e relatório não criado. Em todos, o robô para com uma mensagem específica e envia o alerta por e-mail.

<!-- Inserir prints: tabela pedidos, relatório Excel, e-mail recebido -->

## 🚀 Status

✅ **Concluído.** Projeto aprovado na certificação **Bot Builder Rocketbot Expert – Level 3**, emitida pela Rocketbot em 27/11/2026 ([validar certificado](https://certificate.rocketbot.co/validate/?token=fee75ba6-08d1-f0ca-6f1a-2501f38c6862)). Robôs testados de ponta a ponta e executados pelo Rocketbot Orchestrator (ROC).

## 🇪🇸 Resumen en español

Robot de reposición de inventario de una librería ficticia, desarrollado en Rocketbot para la certificación BBRE 3. Integra Web, JavaScript, Excel, FTP, XML, sistema legado (sin imágenes), Python, SQLite, correo y Orchestrator, con arquitectura de robot principal y sub-robots, configuración externa, reejecución segura, validación de cada apertura y conexión, y manejo de errores centralizado con alerta por correo. Proyecto aprobado en la certificación BBRE 3 (27/11/2026).

## 👤 Autor

**Eduardo Martins**
Data Science | Automação | Dados | Desenvolvimento

[LinkedIn](https://www.linkedin.com/in/eduardo-martins-72a46b267/) · [GitHub](https://github.com/eduardo-martins-tech)
