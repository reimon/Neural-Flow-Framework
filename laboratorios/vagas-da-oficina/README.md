# Vagas da oficina

Uma oficina tem dez vagas. A primeira pessoa recebe o número 1. A décima ainda entra; a décima primeira fica de fora. Você vai corrigir a função que toma essa decisão e mostrar, com um teste, por que ela funciona.

## 1. Corrija a última vaga

Use Python 3.10 ou superior. Para praticar sem conta, baixe o projeto pelo botão **Code → Download ZIP** do GitHub e extraia a pasta. Se já tem um clone, use-o. Abra um terminal na pasta que contém o README principal. No Windows, use Git Bash para os comandos abaixo e, se necessário, substitua `python3` por `py -3`.

Crie sua pasta de trabalho **uma vez**. Você pode fazer as mesmas cópias pelo explorador de arquivos.

```bash
mkdir minha-oficina
cp laboratorios/vagas-da-oficina/inicio/oficina.py minha-oficina/
cp laboratorios/vagas-da-oficina/test_oficina.py minha-oficina/
cd minha-oficina
python3 -m unittest -v test_oficina
```

Procure a linha com `FAIL`. O teste chama a função com o número 10. Ele espera `True` (aceita), mas recebe `False` (recusa). Abra `oficina.py` nessa mesma pasta, ajuste a comparação, salve e rode novamente **apenas o último comando**. Você terminou quando os três testes passam e consegue explicar o que acontecia com a décima pessoa.

<details><summary>Dica 1 · Leia o teste</summary>

Abra `test_oficina.py` e encontre `test_decima_inscricao`. A mensagem depois de `assertTrue` explica por que esse resultado deveria ser verdadeiro.
</details>

<details><summary>Dica 2 · Experimente os números</summary>

Na linha que começa com `return`, imagine primeiro 9 e depois 10 no lugar de `numero_da_inscricao`. Em qual dessas tentativas o número é igual ao total de vagas?
</details>

<details><summary>Dica 3 · Confira a comparação</summary>

Em Python, `<` significa “menor que”. O operador `<=` também aceita a igualdade. Qual deles descreve a última vaga?
</details>

## 2. Abra seu primeiro pull request

Um *pull request* (PR) é um pedido de revisão de uma mudança. Para esta etapa, você precisa do Git instalado, de uma conta no GitHub e de um nome e e-mail configurados para seus commits. Você pode usar o e-mail privado fornecido pelo GitHub. No primeiro envio, siga o pedido de autenticação do Git. Para praticar, use **Fork** no GitHub para criar sua cópia do Neural-Flow. Clone o fork pelo endereço em **Code** e abra o terminal na raiz desse clone. Em **Actions**, habilite os workflows do seu fork se o GitHub pedir. Se quiser praticar os botões antes, faça a [introdução interativa do GitHub Skills](https://github.com/skills/introduction-to-github).

```bash
git switch -c primeira-oficina
```

- **Continuando da etapa 1:** use sua pasta `minha-oficina` corrigida. Se fez a etapa em um ZIP ou outro clone, copie essa pasta para a raiz do fork.
- **Começando direto pelo PR:** execute os comandos abaixo na raiz do fork para começar com a função já corrigida.

```bash
mkdir minha-oficina
cp laboratorios/vagas-da-oficina/resolvido/oficina.py minha-oficina/
cp laboratorios/vagas-da-oficina/test_oficina.py minha-oficina/
```

Acrescente um caso à classe `TestVagas` de sua cópia. Por exemplo, o que deve acontecer com a inscrição número 1? Siga o formato de um método existente e dê ao teste um nome que comece com `test_`.

```bash
cd minha-oficina
python3 -m unittest -v test_oficina
cd ..
git add minha-oficina/oficina.py minha-oficina/test_oficina.py
git diff --staged
git commit -m "Sprint 13 - testar inscricoes na oficina"
git push -u origin primeira-oficina
```

Na aba **Pull requests** do seu fork, clique em **New pull request**. Escolha **seu fork** como repositório de destino, `main` como base e `primeira-oficina` para comparação. No texto do PR, conte o que acontecia antes, por que a décima pessoa entra agora e qual comando você usou. Se começou pelo exemplo resolvido, descreva qual comportamento seu novo teste comprova.

Em **Checks**, abra **Vagas da oficina / Testes do programa** (ou **Testes do programa**). Para concluir a revisão, confira que a saída lista pelo menos quatro testes, copie para o PR o nome do teste que você acrescentou e explique qual erro ele detectaria. O selo verde sozinho também aparece na cópia resolvida com apenas os três testes originais. **Neural-Flow Gates** verifica a governança do repositório. Se o teste do programa falhar, leia a mensagem, corrija sua cópia e envie a correção na mesma branch.
