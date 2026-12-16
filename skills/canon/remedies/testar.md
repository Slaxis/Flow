# Remédio: testar o que existe

**Chamado por:** cobertura de testes (C2), e por qualquer outro remédio que vá mexer em código que nenhum
teste alcança. **O que cura:** partes sem rede. **Solidez do remédio:** ●●●○○, pelos testes de
caracterização de Feathers.

Este remédio vem antes dos outros. Com a cobertura no vermelho, ele roda primeiro, qualquer que seja o
puxão das outras medidas. Das refatorações geradas por modelos num estudo de 2026, 93,8% tinham risco alto
de quebrar um contrato.

## 1. Confirmar o diagnóstico

Liste os arquivos de produto que nenhum teste alcança, a partir dos imports do grafo e dos caminhos que os
testes rodam. Abra os três que mais mudam (`history.hotspots`). Um arquivo de pesquisa, rascunho ou
gerado não é produto: diga isso e não o conte.

## 2. Os itens

Para cada arquivo, um item que escreve **testes de caracterização**: eles travam o que o código faz hoje,
mesmo o que parece errado, para que uma mudança futura que altere o comportamento apareça. Os testes não
mexem no código, e cada item diz o comportamento que vai travar.

Comece pelos arquivos que o próximo remédio vai mexer, depois pelos que mais mudam. Cada item diz a medida
e o número de agora ("cobertura 55% → acima de 60%").
