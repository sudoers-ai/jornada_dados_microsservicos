**Dica 2: o que está errado.** Copiar a outbox direto para o lake tem dois
furos: os pedidos sem evento (`so-3`, `so-5`) **nunca entram**, e o evento
duplicado de `so-1` entra **duas vezes**. Faltam duas coisas: criar o evento
que falta e deduplicar na entrega.
