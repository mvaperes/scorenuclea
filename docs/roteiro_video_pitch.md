# Roteiro do Vídeo Pitch — ScoreNÚCLEA

**Duração total:** ≤ 5 minutos
**Equipe:** Fernando · Henry · Marcos (DataSquad)
**Formato:** gravação com tela compartilhada do dashboard durante a demo

---

## Antes de gravar — checklist

- [ ] Dashboard publicado e acessível em URL pública
- [ ] Cada apresentador testou o microfone
- [ ] Ensaiou pelo menos 2 vezes inteiras com cronômetro
- [ ] Tem o PPT aberto numa tela e o dashboard na outra (ou trocar de tela)
- [ ] Gravar em 1080p, com fundo neutro/desfocado, boa iluminação
- [ ] Subir no YouTube como **Não listado** (não privado, senão a banca não acessa)

---

## Estrutura cronometrada

### Bloco 1 — Abertura e contexto (0:00 → 0:30) · *Fernando*

> "Olá! Somos a equipe DataSquad da turma 1TSCOR da FIAP. Eu sou o Fernando, junto com o Henry e o Marcos. Estamos aqui para apresentar o **ScoreNÚCLEA**, nossa solução para o desafio Núclea de impulsionar o mercado de FIDCs com inteligência analítica.
>
> O mercado brasileiro de FIDCs movimenta mais de **400 bilhões de reais** em estoque, mas a precificação do risco de cada boleto cedido ainda depende de análises lentas e fragmentadas. Uma falha nessa avaliação impacta a valoração de fundos inteiros — e gera perdas evitáveis para investidores."

**Tela:** slide 1 (capa) → slide 3 (contextualização)

---

### Bloco 2 — Objetivo (0:30 → 1:00) · *Henry*

> "Nosso objetivo foi **desenvolver um modelo preditivo de risco de inadimplência para recebíveis de FIDCs**, integrado a um dashboard interativo, que permita a gestores de FIDC e à equipe de risco da Núclea precificar carteiras com base em dados, ao invés de análises manuais.
>
> Para isso, construímos três entregas: um modelo de Machine Learning, um pipeline de enriquecimento com dados externos, e um dashboard pronto para uso."

**Tela:** slide 4 (objetivo)

---

### Bloco 3 — Proposta de Solução (1:00 → 2:00) · *Marcos*

> "A solução foi construída em quatro etapas. Primeiro, **engenharia de features**: a partir da base de 7.118 boletos e 4.612 CNPJs fornecida pela Núclea, derivamos 13 features — todas sem data leakage, ou seja, nenhuma informação de pagamento entra como preditor.
>
> Segundo, **enriquecimento externo**: integramos a taxa SELIC mensal do BACEN e mapeamos cada beneficiário ao seu setor CNAE, com um índice proxy de crescimento setorial.
>
> Terceiro, **modelagem**: treinamos um XGBoost com `scale_pos_weight` automático para lidar com o desbalanceamento — apenas 7,7% dos boletos são inadimplentes. O modelo atinge **AUC-ROC de 0,9222** em holdout 20% estratificado, com 94% de acurácia.
>
> Quarto, **dashboard interativo**: agora vamos ver."

**Tela:** slide 5 (etapas) → slide 6 (arquitetura) → slide 9 rápido (métricas)

---

### Bloco 4 — Demonstração ao vivo (2:00 → 4:00) · *Marcos*

> "Esse é o ScoreNÚCLEA em produção. No topo, vemos cinco KPIs da carteira: 7.118 boletos, score médio 834, valor exposto de 165 milhões de reais, 748 boletos em alto risco (10,5%) e probabilidade média de inadimplência de 16,6%.
>
> Aqui no gauge à esquerda, o score médio. À direita, a distribuição em três faixas: 81% baixo risco em verde, 8,5% médio em amarelo, 10,5% alto risco em vermelho.
>
> Vou filtrar por um setor específico — vamos ver Comércio Atacadista *(clica no filtro)*. Os números recalculam em tempo real. Vejam que esse setor concentra 35 milhões de reais expostos.
>
> Aqui embaixo, a distribuição de scores — vemos a cauda à esquerda com os boletos de alto risco. Ao lado, o ranking por UF. E na linha de baixo, score médio por setor e valor total exposto por setor — útil pra identificar concentrações.
>
> O dashboard aceita filtros combinados: setor, faixa de risco e período de emissão. Tudo isso roda a partir do arquivo Excel `resultado_scorenuclea.xlsx`, gerado pelo pipeline de treino."

**Tela:** dashboard ao vivo na URL pública, com mouse navegando e usando filtros

---

### Bloco 5 — Benefícios (4:00 → 4:30) · *Henry*

> "Os benefícios diretos para a Núclea e seus clientes são quatro. Primeiro: **redução estimada de até 30% nas provisões** de inadimplência ao identificar carteiras de alto risco antes da cessão. Segundo: tempo de análise cai de **dias para segundos**. Terceiro: precificação estratégica do deságio com base em risco real. E quarto: o pipeline é **auditável e reproduzível**, alinhado às novas exigências da CVM Resolução 175 para FIDCs."

**Tela:** slide 10 (benefícios)

---

### Bloco 6 — Conclusão e mensagem final (4:30 → 5:00) · *Fernando*

> "Nossos próximos passos incluem otimização de hiperparâmetros com Optuna, cross-validation k-fold, upload de carteiras direto no dashboard e integração com Microsoft Fabric para Power BI.
>
> O ScoreNÚCLEA mostra que machine learning aplicado com rigor — sem data leakage, com métricas auditáveis e visualização acessível — transforma a forma como o mercado de FIDC enxerga o risco.
>
> Obrigado pela atenção. **Que a Núclea continue conectando o mercado financeiro brasileiro — e que a inteligência analítica conecte cada vez mais decisões a dados reais.**"

**Tela:** slide 12 (conclusão) → slide 15 (obrigado)

---

## Dicas de gravação

- **Velocidade de fala:** ~ 130 palavras por minuto. O script acima está dimensionado pra isso.
- **Não leia o slide** — fale para a câmera ou para o conteúdo do dashboard. Use os slides como apoio.
- **Transições suaves entre quem fala:** "passo a palavra para o Marcos para mostrar a demo".
- **Demo é o coração** — não tente economizar tempo no bloco 4. É onde a banca avalia se a solução existe de verdade.
- **Encerre forte:** a última frase fica na cabeça da banca. Treine ela algumas vezes.

## Após gravar

1. Edite no DaVinci Resolve (gratuito) ou CapCut. Corte pausas longas.
2. Adicione legenda curta no topo com nome do projeto.
3. Exporte em 1080p H.264.
4. Suba no YouTube como **Não listado**.
5. Cole o link no PPT (slide 13 e slide 14) e no README do GitHub.
