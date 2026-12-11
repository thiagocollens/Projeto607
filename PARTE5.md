# Parte 5 — Melhorias do sistema

Nesta parte o sistema ganha **visual profissional** e novos recursos usados no dia a dia de uma empresa.
Você não precisa programar nada: o objetivo é **conhecer, testar e documentar** cada melhoria.

---

## O que foi melhorado

| Área | O que mudou |
|---|---|
| **Visual** | Identidade da Transul Transporte (azul e laranja), ícones, cartões, avatares com as iniciais, tela de login em duas colunas |
| **Página inicial** | Indicadores (pessoas, cidades, imagens) e gráfico de pessoas por cidade |
| **Celular** | Menu "hambúrguer" e tabelas que rolam para o lado |
| **Modo escuro** | Botão da lua no topo; o navegador lembra a escolha |
| **Lista de pessoas** | Paginação (10 por página) e ordenação clicando no título da coluna |
| **Exportar CSV** | Botão na lista; exporta respeitando a busca e a ordem da tela |
| **Perfis de acesso** | **Administrador** (tudo) e **Usuário** (cadastra, edita, busca e exporta; não exclui) |
| **Usuários** | Página para o administrador criar usuários, mudar perfis e remover |
| **Backup** | O administrador baixa um `.zip` com os dados em CSV |
| **Cadastro em lote** | Linhas com erro voltam em vermelho, com o motivo; as válidas já ficam salvas |
| **Detalhes** | Telefone com máscara `(98) 99999-9999`, janela de confirmação ao excluir, avisos que somem sozinhos, galeria com zoom |

---

## Como colocar para rodar

Igual à Parte 3. Se você já tinha o sistema rodando, basta **substituir os arquivos**:
o banco é atualizado sozinho (a coluna de perfil é criada) e o usuário que já existia vira administrador.

```bash
pip install -r requirements.txt
python servidor.py
```

---

## Roteiro de testes (checklist)

Marque cada item e tire um print.

**1. Visual**
- [ ] Tela de login aparece com duas colunas
- [ ] Página inicial mostra os indicadores e o gráfico por cidade (cadastre pessoas de cidades diferentes)
- [ ] Modo escuro ligado e desligado
- [ ] Janela do navegador estreita (celular): menu vira "hambúrguer"

**2. Pessoas**
- [ ] Importar um CSV com **25 pessoas** (use o modelo da página "Em lote")
- [ ] Ver a paginação (página 1, 2, 3)
- [ ] Ordenar por Nome, depois por Cidade (clique de novo para inverter)
- [ ] Buscar por um nome e clicar em **Exportar CSV**; abrir o arquivo no Excel
- [ ] Digitar telefone e ver a máscara automática

**3. Cadastro em lote**
- [ ] Salvar 3 pessoas, sendo uma com e-mail repetido: a linha com erro volta em vermelho

**4. Perfis de acesso**
- [ ] Como administrador: criar o usuário `maria` com perfil **Usuário**
- [ ] Sair e entrar como `maria`: o botão de excluir **não aparece**
- [ ] Como `maria`, tentar abrir `/usuarios` e `/backup`: acesso negado
- [ ] Como administrador: tentar excluir o único administrador (o sistema deve impedir)

**5. Backup**
- [ ] Como administrador: baixar o backup e abrir o `.zip`
- [ ] Conferir se o `pessoas.csv` tem todas as pessoas

---

## Perguntas para o relatório

1. Por que existem dois perfis de acesso? Que problema acontece se todos forem administradores?
2. Por que o botão de excluir some para o usuário comum **e** a rota também é bloqueada no servidor?
3. Por que a lista usa paginação? O que aconteceria com 100 mil pessoas sem ela?
4. Por que o backup não inclui as senhas dos usuários?
5. O que é "CSV injection" e por que o sistema altera células que começam com `=`?

---

## Desafios extras (opcional)

- Mude as cores do sistema editando só o início do arquivo `static/estilo.css`.
- Mude o número de pessoas por página (`POR_PAGINA` no `app.py`).
- Para o banco PostgreSQL no Docker, faça também o backup completo:
  `docker compose exec banco pg_dump -U sistema pessoas > copia.sql`
- Escreva um plano de backup para a empresa: quem faz, com que frequência e onde guarda o arquivo.

---

## Para o professor

- Os arquivos novos de visual são `static/estilo.css` (cores nas variáveis do início) e `static/app.js`.
- As regras de acesso estão no decorador `so_admin` e na função `exigir_login` do `app.py`.
- Sugestão de "incidente": apague o único administrador direto no banco e peça aos alunos para recuperarem o acesso (dica: `ADMIN_USUARIO` / `ADMIN_SENHA` no `.env` só valem quando **não existe nenhum** usuário).
- Segurança ainda não coberta (bom tema para discussão): proteção CSRF e limite de tentativas de login.
