[Lee esta página en español](README.md)

# ExamBase

A tool that saves practice exam questions in files, so you can study them on your computer.

![Three steps: you paste the address of an exam, a GitHub task collects the questions and you download a ZIP file to study.](docs/images/study-bank.en.svg)

## The idea in one minute

You are preparing a certification exam. The practice questions are spread over many pages of a web site, ExamBase, and you want to study them offline.

With this tool:

1. **🔗 Paste.** You give the address of the exam.
2. **⚙️ Wait.** GitHub goes through the pages and gathers questions, answers and images.
3. **⬇️ Download.** You get a ZIP file, a package with everything inside.
4. **📖 Study.** You open a page in your browser, without internet.

**Before you use it:** the questions belong to their authors. Keep and share only what you are allowed to copy. In a public repository, anyone can see the banks.

## Words you will find

| Word | What it means |
| --- | --- |
| Bank | The saved questions of one exam. |
| Actions | The part of GitHub that runs tasks by itself. |
| Slug | The short name of a vendor in an address, such as `google-cloud`. |
| Partial | A bank that is still missing something. |

## Quick start

To read a bank that is already saved there is nothing to install:

1. Open the folder [bancos](bancos), choose a vendor and an exam.
2. Download `resultado.zip` and unzip it.
3. Open `preguntas.html` with your browser. You will see the questions and can search with Ctrl+F.

To create or update a bank, open **Actions** in GitHub and choose a task. You need permission to run tasks in the repository or in your own copy. The steps are in the [Actions guide](GITHUB_ACTIONS.md). The names of the tasks are in Spanish.

| Task | Field to fill | What it does |
| --- | --- | --- |
| Actualizar un examen (update an exam) | URL of the exam | Creates or renews a bank, or continues a partial one. |
| Extraer exámenes por proveedor (exams by vendor) | Slug, for example `google-cloud` | Processes a group of pending exams of that vendor. |
| Actualizar catálogo de proveedores (update the catalog) | Slug or `all` | Renews the list of exam links. |

## One step further: what happens inside

![The ZIP brings a page to read the questions, a folder for an AI and a report of what is missing.](docs/images/inside-zip.en.svg)

The ZIP brings `preguntas.html` to read, the `para_ia` folder for an AI and a report of what is missing.

One task runs by itself every day and takes the vendors in turns. If the site denies access, it keeps what it had and pauses that vendor for seven days. There is no guarantee that the site allows automatic collection. The answers come from the source and should be reviewed.

## Go deeper

The documents are in Spanish.

| If you want to | Read |
| --- | --- |
| Know the schedule, the limits and the validation | [Reference](docs/reference.md) |
| Turn on and use the tasks | [Actions guide](GITHUB_ACTIONS.md) |
| Understand how the banks are kept | [Banks](bancos/LEEME.md) |

## Contributing

Propose a change with a pull request on GitHub. The tests are explained in the [reference](docs/reference.md).

## License

No license was chosen yet, so the rights to the code stay with its author. The questions belong to their own owners.
