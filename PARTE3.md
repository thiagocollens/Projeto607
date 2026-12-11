# Parte 3 — Colocando o sistema no ar

## O cenário

Você acabou de entrar na **Transul Transporte** como analista de sistemas.
O time de desenvolvimento entregou o *Cadastro de Pessoas* (Partes 1 e 2) e o gestor pediu:

> "Preciso que esse sistema fique **rodando no servidor**, sem ninguém precisar abrir o editor de código. Me avise quando estiver no ar."

Sua missão: colocar o sistema em funcionamento como se fosse em uma empresa.
Em desenvolvimento usamos `python app.py` (modo debug). **Em produção, não.**

---

## Nível 1 — Sistema no ar (obrigatório)

**1. Preparar o ambiente**

```bash
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Linux/Mac
pip install -r requirements.txt
```

**2. Configurar (como a empresa faz)**

Copie `.env.example` para `.env`, troque o `SECRET_KEY` por uma chave sua e defina `ADMIN_USUARIO` e `ADMIN_SENHA` (é o login que você usará para entrar no sistema).
Configurações e senhas ficam no `.env`, nunca dentro do código.

**3. Subir o servidor de produção**

```bash
python servidor.py
```

**4. Verificar**

- Abra http://localhost:8000 → aparece a tela de login; entre com o usuário e a senha do `.env`.
- Abra http://localhost:8000/saude → deve mostrar `{"banco":"conectado","status":"ok"}`.
- Cadastre 3 pessoas e importe um CSV.
- Pare o servidor (Ctrl+C), suba de novo e confirme que **os dados continuam lá**.

**5. Acessar de outro computador**

Descubra o IP da sua máquina (`ipconfig` ou `ip a`) e peça a um colega para abrir
`http://SEU-IP:8000`. Se não abrir, pense: firewall? mesma rede? porta correta?

---

## Nível 2 — Banco de verdade com Docker (desafio)

Empresas não usam arquivo SQLite: usam um banco como PostgreSQL.
Com o Docker instalado, **um único comando** sobe o sistema e o banco:

```bash
docker compose up -d --build
```

Verificações:

```bash
docker compose ps              # os dois serviços devem estar "running"
docker compose logs sistema    # logs do sistema
docker compose down            # desliga (os dados ficam guardados no volume)
docker compose up -d           # liga de novo: os cadastros continuam?
```

Acesse http://localhost:8000/saude para confirmar a conexão com o PostgreSQL.

---

## Checklist de entrega

Envie ao "gestor" (professor) um print de cada item:

- [ ] Sistema aberto no navegador, rodando com `servidor.py` (ou Docker)
- [ ] Página `/saude` com status ok
- [ ] Pelo menos 5 pessoas cadastradas (3 manuais + importação CSV)
- [ ] Dados mantidos após desligar e ligar o sistema
- [ ] Acesso feito por **outro computador** da rede
- [ ] Arquivo `.env` configurado (sem enviar a senha no print!)

## Relatório curto (5 linhas)

1. O que foi feito para colocar o sistema no ar?
2. Qual problema apareceu e como você resolveu?
3. Qual a diferença entre `python app.py` e `python servidor.py`?
4. Por que as senhas ficam no `.env` e não no código?
5. O que você faria para o sistema não perder dados se o servidor quebrasse? (dica: backup)

---

## Dicas rápidas (problemas comuns)

| Problema | Provável causa |
|---|---|
| `Address already in use` | Outra coisa usa a porta 8000. Mude `PORTA` no `.env`. |
| `ModuleNotFoundError` | Ambiente virtual não ativado ou `pip install` não executado. |
| Outro PC não acessa | Firewall bloqueando a porta ou computadores em redes diferentes. |
| `/saude` mostra erro 503 | Banco fora do ar ou `DATABASE_URL` errada. |
| Docker: sistema reinicia sem parar | Veja `docker compose logs sistema`. |

## Para o professor (opcional)

Uma forma simples de criar "incidentes" é estragar algo de propósito antes da entrega:
trocar a senha do banco no `.env`, ocupar a porta 8000 ou apagar o arquivo `.env`
e pedir que os alunos descubram o motivo usando `/saude` e os logs.
