**Dica 2: o que está errado.** `payload["cupom"]` estoura (`KeyError`) nos
eventos v1, que nasceram antes do campo existir. O consumidor novo precisa ser
**compatível para trás**: ler o evento antigo sem assumir que o campo novo está lá.
