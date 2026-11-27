const chaveMensagens = 'portfolio-kaua-mensagens-v1';

function identificador() {
    return globalThis.crypto?.randomUUID?.() || Date.now().toString(36) + Math.random().toString(36).slice(2);
}

function lerMensagens() {
    const valor = localStorage.getItem(chaveMensagens);
    if (valor === null) {
        const exemplos = Array.from({ length: 20 }, function(_, indice) {
            return {
                id: identificador(),
                nome: 'Visitante de teste ' + (indice + 1),
                email: 'visitante' + (indice + 1) + '@example.test',
                assunto: 'Teste do portfólio ' + (indice + 1),
                mensagem: 'Mensagem de demonstração para testar a consulta, edição e exclusão no painel.',
                criadoEm: new Date().toISOString(),
                envio: 'teste'
            };
        });
        salvarMensagens(exemplos);
        return exemplos;
    }
    const mensagens = JSON.parse(valor);
    if (!Array.isArray(mensagens)) throw new Error('O armazenamento das mensagens está inválido.');
    return mensagens;
}

function salvarMensagens(mensagens) {
    localStorage.setItem(chaveMensagens, JSON.stringify(mensagens));
}

function validarMensagem(dados) {
    if (dados.nome.length < 2 || dados.nome.length > 100) throw new Error('Digite um nome de 2 a 100 caracteres.');
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(dados.email) || dados.email.length > 190) throw new Error('Confira o e-mail informado.');
    if (dados.assunto.length < 3 || dados.assunto.length > 120) throw new Error('Digite um assunto de 3 a 120 caracteres.');
    if (dados.mensagem.length < 10 || dados.mensagem.length > 3000) throw new Error('A mensagem deve ter de 10 a 3000 caracteres.');
}

function cadastrarMensagem(dados, envio = 'pendente') {
    validarMensagem(dados);
    const mensagens = lerMensagens();
    const registro = { ...dados, id: identificador(), criadoEm: new Date().toISOString(), envio: envio };
    mensagens.unshift(registro);
    salvarMensagens(mensagens);
    return registro;
}

function editarMensagem(id, dados) {
    validarMensagem(dados);
    const mensagens = lerMensagens();
    const indice = mensagens.findIndex(function(item) { return item.id === id; });
    if (indice === -1) throw new Error('Esta mensagem não está mais disponível.');
    mensagens[indice] = { ...mensagens[indice], ...dados };
    salvarMensagens(mensagens);
}

function excluirMensagem(id) {
    salvarMensagens(lerMensagens().filter(function(item) { return item.id !== id; }));
}

function registrarEnvio(id, situacao) {
    const mensagens = lerMensagens();
    const item = mensagens.find(function(mensagem) { return mensagem.id === id; });
    if (item) {
        item.envio = situacao;
        salvarMensagens(mensagens);
    }
}

async function notificarMensagem(mensagem) {
    if (!/^https:\/\/formspree\.io\/f\/[a-zA-Z0-9]+$/.test(perfil.formulario)) {
        throw new Error('A mensagem ficou salva neste navegador, mas o envio de e-mail ainda não está configurado.');
    }
    const controle = new AbortController();
    const limite = setTimeout(function() { controle.abort(); }, 12000);
    try {
        const dados = new FormData();
        dados.set('name', mensagem.nome);
        dados.set('email', mensagem.email);
        dados.set('subject', mensagem.assunto);
        dados.set('message', mensagem.mensagem);
        const resposta = await fetch(perfil.formulario, {
            method: 'POST',
            headers: { Accept: 'application/json' },
            body: dados,
            signal: controle.signal
        });
        if (!resposta.ok) throw new Error('O serviço de e-mail não confirmou o envio. A mensagem está salva neste navegador.');
    } finally {
        clearTimeout(limite);
    }
}
