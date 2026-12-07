# DebtLens AI — LegacyTech
PoC acadêmica de apoio à evolução de sistemas legados Python. Não é auditoria automática nem ferramenta de correção de código.

## Executar (Windows, Linux ou macOS)
1. Instale Python 3.10 ou superior, se necessário: https://www.python.org/downloads/.
2. Extraia o ZIP e abra um terminal na pasta DebtLens.
3. Execute `python app.py` (Windows: `py app.py` também funciona; Linux/macOS: `python3 app.py`).
4. Abra http://127.0.0.1:8765 se o navegador não abrir automaticamente.
5. Clique em **Analisar dívida técnica**. O exemplo ERP fictício já vem carregado.
6. Troque o módulo alvo de checkout.py para theme.py e analise novamente. Observe os scores. Pode editar ou importar arquivos Python próprios. Pare o servidor com Ctrl+C.

Sem dependências externas, API, chave ou internet. O servidor é local; não publique o servidor HTTP de desenvolvimento diretamente na internet.

## Problema e proposta
Em um ERP legado, mudanças em faturamento podem propagar efeitos a relatórios e checkout. Pressão por entregas, acoplamento, decisões pouco documentadas e falta de testes dificultam manutenção e aumentam risco de regressão. Dívida técnica é o custo futuro decorrente de condições ou decisões técnicas subótimas; não é sinônimo de qualquer defeito ou código antigo. Principal é o esforço de tratamento; juros são custos adicionais de conviver com a dívida. O score deste protótipo não mede nenhum deles diretamente.

Usuários: desenvolvedores, líderes técnicos e mantenedores. O objetivo é transformar indícios dispersos em um backlog contextualizado para decidir o que investigar antes de uma mudança. Não executa o código recebido.

## Arquitetura e IA
- Interface HTML/CSS/JS, API local Python (`http.server`), motor independente (`engine.py`).
- Naive Bayes multinomial supervisionado: 56 exemplos sintéticos rotulados, 8 por classe, corpus no código. Tokenização por palavras, probabilidades condicionais com suavização de Laplace, priors uniformes, normalização em log. Classifica comentários TODO/FIXME/HACK/XXX em seis tipos de dívida ou Não dívida. Menos de dois tokens conhecidos ou confiança inferior a 40%: Incerto. A confiança é uma estimativa interna não calibrada, não garantia de acerto. Não usa LLM ou API externa.
- AST Python: complexidade aproximada (1 + decisões selecionadas), limiar 6. Não equivale à complexidade ciclomática completa. Grafo de imports absolutos entre arquivos recebidos: detecta ciclos e calcula dependentes transitivos.
- Score = 4S + 3C + 2A + 5M. S: severidade por categoria (2–4); C: criticidade informada (1–5, padrão 3); A: número de dependentes transitivos limitado a 5; M: 1 se o módulo alvo é o próprio arquivo ou um dependente, senão 0. Máximo 46. Peso e limiar são decisões heurísticas, não aprendidas nem validadas empiricamente. Não dívida/Incerto vão para triagem, com score 0.
- Evidência de arquivo/linha, classe, origem, confiança quando aplicável, decomposição do score, ação sugerida por categoria e exportação JSON. As ações são templates, não geração por IA.

## Originalidade
Inspirado em DebtViz (classificação de dívida autoadmitida), Arcan (estrutura) e AnaConDebt (priorização contextual). A contribuição da PoC é combinar classificação de comentários, análise de dependências e uma alteração planejada para recalcular a ordem de investigação. Não se afirma ineditismo científico.

## Demonstração e validação
Caso fictício de ERP de seis módulos, incluído em demo.py. Para checkout.py, a execução de referência encontrou seis indícios e um comentário de nova funcionalidade separado. Primeiro: falta de testes em billing.py (42); segundo: concentração de conhecimento em taxes.py (40); complexidade e workaround em billing.py (38 cada). Trocar o alvo para theme.py reduz em cinco pontos os itens antes relacionados ao checkout e eleva em cinco o item de theme.py. A alteração do score não comprova mudança de risco real.

Execute `python -m unittest -v`. Oito testes verificam classificação de exemplos, cenário, propagação, ciclo, erro sintático, comentários versus strings e abstinência. São testes funcionais, não avaliação estatística de acurácia. O arquivo resultado-exemplo.json contém saída realmente produzida pelo motor. 

## Limitações e evolução
Corpus pequeno e artificial; vocabulário limitado; falsos positivos/negativos; comentários podem estar desatualizados. Imports relativos, dinâmicos, dependências externas e execução real não são mapeados; arquivos com erro sintático são ignorados e sinalizados. A criticidade depende do usuário, categorias e pesos podem ser inadequados, itens podem duplicar uma mesma causa. Não inferir ausência de dívida pela ausência de alertas. Validar com testes de caracterização, revisão de código, especialistas e histórico. Futuro (não implementado): integração Git/CI, análise multilíngue, calibração com dados reais, histórico de dívida, feedback humano e previsão de esforço. 

## Referências
- Cunningham, W. The WyCash Portfolio Management System (1992), https://doi.org/10.1145/157709.157715
- Martini, A.; Bosch, J. The magnificent seven: Towards a systematic estimation of technical debt interest (2017), https://doi.org/10.1145/3120459.3120467
- Arcan: https://docs.arcan.tech/
- DebtViz: https://github.com/yikun-li/visdom-satd-management-system
- Python AST: https://docs.python.org/3/library/ast.html

## Publicação
Crie um repositório público novo em https://github.com/new e envie os arquivos desta pasta (não o ZIP sozinho). Inclua este README. Confira o acesso em janela anônima. Grave a demonstração local e entregue os dois links no Canvas. Não envie código confidencial. Consulte as regras da disciplina sobre uso e declaração de IA na elaboração do trabalho.
