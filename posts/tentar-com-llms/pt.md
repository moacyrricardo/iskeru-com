---
title: "Tentar com LLMs é o primeiro passo pra entregar"
slug: tentar-com-llms
lang: pt-BR
date: 2026-12-23
author: Moacyr Ricardo
tags: [claude code, antigravity, hardware, mifi, prototype, rich-html, produto]
reading_time: ~6 min
summary: "Tentei habilitar uma opção num modem 4G e acabei com features novas; pedi um manual pro carregador do carro e acabei consertando."
cover: poster-produto-bao.png
---

# Tentar com LLMs é o primeiro passo pra entregar

**TL;DR:** Tentei habilitar uma opção num modem 4G e acabei com um revamp e features novas. Com o carregador veicular foi parecido: pedi um manual de desmontagem e acabei consertando ele.

![Cartaz na parede com a frase Produto bão é produto NO AR](poster-produto-bao.png) ![Cartaz na parede com a frase Do. There is NO try., com o or do not riscado e o Mestre Yoda desenhado ao lado](poster-there-is-no-try.png)

Dizem que o Santos Dumont falava isso aí: produto bão é produto no ar. Não sei se é verdade, mas essa frase ficava na parede do segundo escritório do QuintoAndar, e quem pendurou ([André](https://www.linkedin.com/in/andrepenha/), [Péricles](https://www.linkedin.com/in/periclesgumerato/), [Diego](https://www.linkedin.com/in/diequeiroz/)) fez ela ganhar um papel de destaque no meu processo de trabalho. Não é uma filosofia nova: o Markinho já falava "Done is better than perfect". Mas pra chegar no done, precisa do *try*.

Na outra parede tinha esse do 'mestre fyoda' (quase certeza de que era do Péricles): "Do or do not. There is NO try.". Enquanto naquela época, meados de 2014, a ideia era a gente se comprometer a resolver os pepinos, hoje eu acho mais importante iniciar as coisas. LLMs permitem a gente chegar no resultado uma vez que a gente acerta a pergunta. E às vezes a gente não sabe a pergunta mesmo: então jogar fora e testar de novo pode ser um jeito de chegar nela. Então só faz - só tenta. Ou, se você for fã da Nike, no bom e velho *just do it*. Com as ferramentas certas, você consegue ir iterando e vendo a pergunta surgir diante dos seus olhos. Pra mim funcionou prototipar e organizar em relatórios: senta que lá vem história.

Foram duas situações - não simultâneas e com propostas diferentes:

- **Um modem 4G encostado**, aquele roteador 4G de bolso com bateria. Usava como rede portátil tirando meu chip (nas festas das crianças, por exemplo, é ele que segura as caixinhas Google Nest de som), mas a interface parecia de 2012, sem controle nenhum de quem conecta, e nos EUA ele não pegou 4G. Ele tem bateria própria.
- **O carregador de parede do carro elétrico**, 7,4 kW, 32 A, que levou um puxão no cabo e parou de funcionar.

Nos dois, comecei do mesmo jeito: um prompt direto sem muita pretensão - ainda sem saber o que fazer com o que viria de resultado.

## Rascunho: um plano ou uma tela

O primeiro passo nunca foi um plano detalhado. Foi um rascunho concreto, gerado pela IA, que eu conseguia segurar na mão: ou uma tela, ou um manual.

**No MiFi, uma tela.** Antes de mexer em qualquer coisa no aparelho, peguei os arquivos da interface original e pedi: "use /prototype:mockup to improve its look and feel and ux". O [/prototype:mockup](https://moacyrricardo.github.io/skills/prototype-guide.html) é uma skill que eu uso pra isso: ele clona a tela real e aplica só a mudança, num HTML clicável. Em vez de discutir como a interface nova deveria ser, eu tinha ela pra clicar, errar e ajustar. Três semanas depois, quando perguntei se dava pra transformar o MiFi num repetidor de wifi, um dos primeiros passos foi de novo um mockup, que acabou virando a "fonte da verdade" das telas na especificação.

**No carregador, um manual.** Tirei umas fotos e abri uma sessão no Antigravity (o agente do Google): "help me find disassemble instructions and build me a fix manual using /rich-html:report". O [/rich-html:report](https://moacyrricardo.github.io/skills/rich-html-guide.html) é outra skill minha: junta as fontes e monta um documento HTML com a conclusão em cima e a evidência um clique abaixo.

![O carregador fechado, com o cabo escapando da entrada e os fios coloridos expostos depois do puxão](carregador-cabo-puxado.jpg)

E o primeiro manual estava errado. Montado só com as fotos de fora, ele culpava uma porca faltando na entrada do cabo. Mas cumpriu o papel de rascunho: me disse como abrir, e me deu o aviso que todo manual sério dá, de desligar o disjuntor e medir 0 V antes de encostar em qualquer coisa. E fez alguns guias visuais (coisa que direciono na minha skill) pra mostrar o que ele achava que poderia ter rolado com os cabos.

## Teste: fotos, scripts e até um APK

O rascunho não precisava estar certo. Precisava me levar a testar.

**No carregador, o teste foi abrir e fotografar.** Com o painel aberto, novas fotos mostraram o problema real: os fios tinham sido arrancados do bloco de terminais. Um deles, o marrom, estava meio mastigado (esse eu isolei sem nem falar com o AGY - nem pra tudo a gente precisa deles, rs). Com essas novas fotos veio o segundo manual, agora certo:

- qual fio vai em qual terminal, com o alerta de que o terra fica no **meio** e não na ponta (é fácil trocar);
- o que é o anel azul por onde passam os fios: um sensor de corrente residual, que corta tudo se perceber fuga pra terra.

**No MiFi, o teste foi sondar o Android.** Pra começo de conversa, nem dava pra entrar: pro computador ele era um pendrive vazio. Uma página escondida do próprio fabricante ligou o ADB, e descobrimos que ele é, na prática, um celular Android 4.4 sem tela, com root de fábrica. A partir daí, cada pergunta virou um script:

- **4G nos EUA:** um cliente de diagnóstico da Qualcomm escrito na hora leu a configuração de bandas: das que o rádio suporta, só uma é usada nas terras trumpianas. É hardware, não tem conserto, e isso ficou claro muito rapidamente (minha hipótese inicial era que poderia estender/customizar o app pra permitir roaming).
- **A interface nova sumiu no primeiro reboot.** O app do fabricante reescrevia a interface original a cada boot.
- **SMS:** o fabricante tinha desligado de fábrica, e o modem recebia a mensagem e jogava fora. Foram cinco tentativas até descobrir que o Android 4.4 só entrega SMS pra um app instalado. Então a gente fez um APK de 4,8 KB.
- **Repetidor:** dois dias testando no aparelho, com kernel travando, o Android religando o hotspot sozinho, e uma reviravolta: o app do fabricante, que em novembro a gente tinha descartado modificar, é assinado com a chave de teste pública do Android.

## No ar: conserto e "deploy"

**O carregador:** consertei eu mesmo, com parafusadeira e fita isolante: por sorte, a puxada só desconectou os terminais. Aqui o "no ar", ou a entrega, começou por perguntar se era possível ter um manual de desmontagem: eu já presumia que ia precisar soldar alguma coisa e queria os esquemáticos. O fato de eu pedir o manual, tirar fotos, pedir diagnóstico e carregar tudo isso num HTML autocontido, acessível numa garagem sem internet (e de os danos terem sido mínimos), permitiu entregar o "carregador no AR".

![Por dentro do carregador: os fios arrancados do bloco de terminais, com as ponteiras soltas](carregador-fios-arrancados.jpg) ![Depois do conserto: os três fios de volta no bloco de terminais, com o terra no meio](carregador-religado.jpg)

**O MiFi:** o deploy virou um hook de inicialização e um servidor pequeno do lado do original, pra que a interface sobrevivesse ao reboot. Com ela no ar, apareceu a próxima vontade: ver quem está conectado. Daí saiu o controle por dispositivo (derrubar alguém, lista de bloqueio, lista de permitidos), depois o SMS, depois uma página de bateria de verdade. Nada disso estava no plano, até porque não tinha plano: cada versão no ar mostrava a próxima. No fim da noite, o [mifi-forge](https://github.com/moacyrricardo/mifi-forge) tinha duas releases.

![Interface original do MiFi no celular: a página de desktop de 2012, minúscula na tela](mifi-antes.png) ![Interface nova do mifi-forge no celular: visão geral com conexão, uso de dados e wifi](mifi-depois.png)

*(imagens com dados de demonstração)*

E o repetidor? Um celular já navegou pela internet do wifi de cima, sem usar 4G. É lento (menos de 1,5 Mbps onde testei, e pra mim tudo bem) e ainda cai de vez em quando, então está [num PR aberto](https://github.com/moacyrricardo/mifi-forge/pull/1). Ainda não está no ar. Mas já voou.

## There is try

Nos dois casos eu não sabia a pergunta quando comecei. Achei que era roaming, era hardware. Achei que era solda, era um terminal solto. Foi tentando, e errando, que a pergunta apareceu, e aí a IA fez o resto.

Desculpa, Mestre Fyoda: *there is try*.

Se você tem um aparelho encostado aí: só tenta.
