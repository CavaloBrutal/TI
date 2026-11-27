# Portfólio de Kauã Leônidas

Trabalho de TI do 4º bimestre do Senac Nações Unidas. Portfólio feito com HTML, CSS, JavaScript e Bootstrap, sem construtor de sites.

## Como abrir

1. Extraia a pasta portfolio-kaua dentro de C:\xampp\htdocs.
2. Inicie o Apache no painel do XAMPP.
3. Abra http://localhost/portfolio-kaua/.

O portfólio não usa MySQL. Também pode ser publicado em uma hospedagem de arquivos estáticos. O endereço usado importa: cada domínio, porta e navegador mantém seu próprio LocalStorage.

## Seções

Apresentação pessoal, formação, experiência com vendas, habilidades, quatro áreas do conhecimento, quatro tendências tecnológicas, galeria de projetos e formulário de contato.

## Painel de mensagens

Abra http://localhost/portfolio-kaua/index.html?painel=mensagens ou use Ctrl + Shift + M na página. O painel fica oculto na navegação normal e permite cadastrar, consultar, editar e excluir mensagens.

Os dados são convertidos para JSON e salvos no LocalStorage, na chave portfolio-kaua-mensagens-v1. No primeiro acesso, quando essa chave ainda não existe, são criados 20 registros de teste. Eles não são enviados por e-mail. Excluir todos os registros mantém a lista vazia, sem recriar os exemplos. Para simular novamente o primeiro acesso, remova essa chave nas ferramentas do navegador e atualize a página; isso apaga os dados locais de teste.

A área oculta não possui login e trabalha somente com as mensagens daquele navegador. Ela não é uma caixa de entrada compartilhada entre todos os visitantes.

## Automação do contato

A ferramenta escolhida foi o Formspree, pois recebe formulários de um site estático e encaminha as mensagens sem colocar senha de e-mail no JavaScript. O endereço do formulário está configurado em assets/js/perfil.js:

https://formspree.io/f/maeokvnq

O formulário salva a mensagem localmente e envia nome, e-mail, assunto e mensagem por HTTPS ao serviço. O código marca o envio como confirmado somente quando a API responde com sucesso. Se houver falha, o registro permanece salvo e a página avisa o visitante. Cadastrar ou editar uma mensagem pelo painel não dispara notificações.

O teste do endpoint foi aceito pelo Formspree, com HTTP 200 e resposta ok: true. O recebimento na caixa de entrada ainda deve ser conferido pelo responsável. Para repetir o teste completo, envie uma mensagem pela página e confira o registro no painel e a chegada da notificação no e-mail. As configurações do destinatário, limites e proteção contra spam são gerenciadas na conta do serviço.

Documentação: https://formspree.io/html/

## Projetos

- **Gato Fofucho**: loja individual em PHP, MySQL, HTML, CSS, JavaScript e Bootstrap. Repositório: https://github.com/CavaloBrutal/gato-fofucho
- **Miltinho Manager**: projeto em grupo de Kauã Davi, Gustavo Gonsaga e Roger Miguel. Cópia pública do código Java com Swing, Spring Boot, JPA e H2 em [projetos/miltinho-manager](projetos/miltinho-manager), com cópia em ZIP para baixar. A captura da galeria é da versão web complementar no Base44, separada do programa Java.
- **IA Academy**: portal educativo em grupo, com Python, Flask e SQLAlchemy. Código em [projetos/ia-academy](projetos/ia-academy), com cópia em ZIP para baixar. A captura mostra a interface do arquivo aluno.html aberto localmente, com gráficos vazios, sem comprovar conexão da página com o backend. O arquivo legado usuarios.txt foi omitido e os valores padrão de credenciais foram removidos das cópias públicas. Miltinho usa DB_USER, DB_PASS e MILTINHO_ADMIN_PASSWORD do ambiente; IA Academy exige SECRET_KEY. Os originais enviados pelo aluno não foram alterados.

As três capturas e a foto pessoal foram fornecidas pelo aluno e mantidas sem alterações. Os exercícios originais de HTML e CSS das aulas também estão disponíveis em projetos/formulario e projetos/flexbox. Os arquivos originais enviados pelo aluno foram preservados.

## Conferência para entrega

- Testar o contato pela página e conferir o recebimento da notificação.
- Conferir o CRUD pelo painel oculto.
- Revisar o site em celular e computador.
- Conferir o código do portfólio e os links dos projetos no repositório https://github.com/CavaloBrutal/TI. As cópias dos códigos fornecidos para Miltinho e IA Academy estão neste mesmo repositório, com a autoria dos grupos preservada.
- Anexar o ZIP final no Teams, conforme o enunciado.

## Referências

CERT.br: https://cartilha.cert.br/fasciculos/

Blockchain: https://www.ibm.com/br-pt/think/topics/blockchain

Automação: https://www.ibm.com/br-pt/think/topics/rpa

Edge Computing: https://www.ibm.com/br-pt/think/topics/edge-computing

Bootstrap 5.3.3, licença MIT: https://getbootstrap.com/

## Repositório

https://github.com/CavaloBrutal/TI

O GitHub guarda o código. Para executar localmente, siga as instruções de abertura com Apache. O ZIP do portfólio deve ser anexado no Teams como backup final.
