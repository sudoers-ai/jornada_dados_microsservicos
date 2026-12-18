# 🪟 Windows: o ambiente com WSL2

> ⬅️ [README principal](../README.md)

A Jornada roda em **Linux**. No Windows, isso é o **WSL2** (uma máquina Linux
dentro do Windows) com o **Docker Desktop**. Faça uma vez; depois é só abrir.

## 1. Ligar o WSL2

No **PowerShell como administrador**:

```powershell
wsl --install
```

Reinicie o computador quando ele pedir. Isso instala o Ubuntu. Na primeira
abertura do Ubuntu, crie um usuário e uma senha do Linux (anote a senha).

## 2. Instalar o Docker Desktop

Baixe em https://www.docker.com/products/docker-desktop/ e instale. Em
**Settings → Resources → WSL Integration**, ligue a integração com o seu Ubuntu.
Em **Settings → Resources**, deixe pelo menos **4 GB** de memória para o Docker.

## 3. Trabalhar DENTRO do Linux

Abra o **Ubuntu** (menu Iniciar). Tudo daqui em diante é no terminal do Ubuntu —
**não** no PowerShell, e **não** na pasta `C:\`. Guarde o projeto dentro do
Linux (por exemplo em `~/jornada`), senão fica lento.

```bash
git clone <endereco-do-repositorio> jornada_dados_microsservicos
cd jornada_dados_microsservicos
make verificar
make subir
```

## 4. Abrir no navegador

Os endereços (`http://localhost:9601/docs` e os outros) funcionam no navegador
do **Windows** normalmente: o WSL2 encaminha as portas sozinho.

## Problemas comuns

| O que aparece | O que fazer |
|---|---|
| `docker: command not found` no Ubuntu | Ligue a WSL Integration no Docker Desktop (passo 2) e reabra o Ubuntu |
| `make: command not found` | `sudo apt update && sudo apt install -y make` |
| Está tudo muito lento | O projeto está em `/mnt/c/...`? Mova para dentro do Linux (`~/`) |
| O Docker não responde | Abra o Docker Desktop e espere o ícone ficar verde |
