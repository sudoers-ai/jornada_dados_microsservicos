# 🆘 Perguntas frequentes

> ⬅️ [README principal](../README.md)

**Uma porta está ocupada.**
As portas deste repositório são a faixa 9600-9619. Abra o `.env` e troque a
porta do serviço reclamado por outra da faixa. Rode `make verificar` de novo.

**`make subir` demora.**
Na primeira vez, o Docker baixa as imagens e constrói a caixa de ferramentas.
Depois é rápido. O Kafka leva alguns segundos para ficar pronto; o
`make subir` espera por ele.

**`Connection refused` / um serviço não responde.**
Veja `make status`. Se algum serviço está parado, `make consertar`. O motivo de
um serviço não subir aparece em `make logs s=<nome>`.

**A conferência diz "ainda não rodou" ou "ainda não foram concluídos".**
A etapa precisa do fluxo rodado: `make passo e=N`. A prova olha o estado do
ambiente, não o que você digitou.

**Um pedido assíncrono não vira "concluído".**
A fila está processando. Espere alguns segundos e confira de novo. Se o
pagamento estava desligado, ele cobra quando voltar.

**Quero recomeçar do zero.**
`make limpar` apaga o banco e os eventos (os seus arquivos em `respostas/` e
`chamados/` continuam). Depois, `make subir`.

**Estou no Windows.**
Use o WSL2. O passo a passo está em [windows.md](windows.md).

**Pedir uma dica tira nota?**
Não. Dica tira **tokens de conhecimento** (no app), não nota. E a primeira é de graça.
