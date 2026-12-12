# Flow: checklist

| Id | Feature | Depende de | Estado | Prova |
|---|---|---|---|---|
| T1 | o teste na mão | | todo | |
| T2 | a versão nos docs |  | dev | README, TESTING, CLAUDE e DESIGN não carregam número de versão (`test_the_docs_a_reader_opens_carry_no_version_number`) |
| T3 | "atualize o flow" | | todo | num clone velho, "atualize o flow" deixa as skills na versão nova |
| T4 | o build num comando | T2 | doing | `python scripts/build.py` dá o zip, ou para na árvore suja, na suíte ou na varredura (`tests/test_build.py`) |
| T5 | CI no GitHub | | todo | um push mostra a suíte verde nos três sistemas |
| T6 | install.sh provado | | todo | um testador num Mac instala e o `/flow` aparece |
| F1 | aviso de preset destoante | | todo | um `indie` com `size` aparece no cabeçalho |
| F2 | pedido ao Flow de fora | | todo | |
| F3 | tokens e tempo no ledger | | todo | |
| F4 | /retro | F3 | todo | |
| F5 | proteção dos testes | | todo | |
| F6 | revisão de PR de um par | | todo | |
| F7 | limpeza de branches | | todo | |
| F8 | outros providers | | todo | |
