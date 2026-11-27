const contato = document.getElementById('formulario-contato');
const avisoContato = document.getElementById('aviso-contato');
const painel = document.getElementById('painel-mensagens');
const formularioPainel = document.getElementById('formulario-mensagem');
const avisoPainel = document.getElementById('aviso-painel');

function mostrarAviso(elemento, texto, erro = false) {
    elemento.textContent = texto;
    elemento.className = erro ? 'alert alert-warning mt-3' : 'alert alert-success mt-3';
    elemento.hidden = false;
}

function dadosFormulario(formulario) {
    const dados = new FormData(formulario);
    return {
        nome: String(dados.get('nome') || '').trim(),
        email: String(dados.get('email') || '').trim(),
        assunto: String(dados.get('assunto') || '').trim(),
        mensagem: String(dados.get('mensagem') || '').trim()
    };
}

function preencherHabilidades(id, itens) {
    const lista = document.getElementById(id);
    itens.forEach(function(texto) {
        const item = document.createElement('li');
        item.textContent = texto;
        lista.append(item);
    });
    lista.closest('section').hidden = itens.length === 0;
}

preencherHabilidades('habilidades-tecnicas', perfil.habilidadesTecnicas);
preencherHabilidades('habilidades-pessoais', perfil.habilidadesPessoais);
if (perfil.foto) {
    const foto = document.getElementById('foto-perfil');
    foto.src = perfil.foto;
    foto.hidden = false;
    document.getElementById('iniciais').hidden = true;
}

try {
    lerMensagens();
} catch (erro) {
    mostrarAviso(avisoContato, 'Não foi possível acessar as mensagens deste navegador. Verifique se o armazenamento local está permitido.', true);
}

contato.addEventListener('submit', async function(evento) {
    evento.preventDefault();
    const botao = contato.querySelector('button[type="submit"]');
    botao.disabled = true;
    let registro;
    try {
        registro = cadastrarMensagem(dadosFormulario(contato));
        contato.reset();
        await notificarMensagem(registro);
        registrarEnvio(registro.id, 'enviado');
        mostrarAviso(avisoContato, 'Mensagem salva e enviada. Obrigado pelo contato!');
    } catch (erro) {
        if (registro) {
            try { registrarEnvio(registro.id, 'falhou'); } catch (_) {}
        }
        const texto = erro.name === 'AbortError' ? 'O envio demorou mais que o esperado. Sua mensagem ficou salva neste navegador.' : erro.message;
        mostrarAviso(avisoContato, texto, true);
    } finally {
        botao.disabled = false;
    }
});

function limparEdicao() {
    formularioPainel.reset();
    document.getElementById('mensagem-id').value = '';
    document.getElementById('titulo-edicao').textContent = 'Cadastrar mensagem';
}

function carregarEdicao(mensagem) {
    limparEdicao();
    document.getElementById('mensagem-id').value = mensagem.id;
    for (const campo of ['nome', 'email', 'assunto', 'mensagem']) {
        formularioPainel.elements.namedItem(campo).value = mensagem[campo];
    }
    document.getElementById('titulo-edicao').textContent = 'Editar mensagem';
    formularioPainel.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

function atualizarPainel() {
    const lista = document.getElementById('lista-mensagens');
    lista.replaceChildren();
    try {
        const mensagens = lerMensagens();
        document.getElementById('quantidade-mensagens').textContent = mensagens.length + ' mensagem(ns) neste navegador';
        if (!mensagens.length) {
            const vazio = document.createElement('p');
            vazio.textContent = 'Nenhuma mensagem cadastrada.';
            lista.append(vazio);
        }
        mensagens.forEach(function(mensagem) {
            const artigo = document.createElement('article');
            artigo.className = 'mensagem';
            const titulo = document.createElement('h3');
            titulo.className = 'h6';
            titulo.textContent = mensagem.assunto;
            const remetente = document.createElement('p');
            remetente.className = 'small mb-2';
            remetente.textContent = mensagem.nome + ' · ' + mensagem.email;
            const texto = document.createElement('p');
            texto.className = 'texto-mensagem';
            texto.textContent = mensagem.mensagem;
            const data = document.createElement('p');
            data.className = 'small text-secondary';
            const situacoes = { enviado: 'Notificação enviada', falhou: 'Notificação não confirmada', teste: 'Registro de teste', local: 'Cadastro pelo painel', pendente: 'Notificação pendente' };
            data.textContent = new Date(mensagem.criadoEm).toLocaleString('pt-BR') + ' · ' + (situacoes[mensagem.envio] || 'Registro local');
            const acoes = document.createElement('div');
            acoes.className = 'd-flex gap-2';
            const editar = document.createElement('button');
            editar.className = 'btn btn-outline-dark btn-sm';
            editar.textContent = 'Editar';
            editar.addEventListener('click', function() { carregarEdicao(mensagem); });
            const excluir = document.createElement('button');
            excluir.className = 'btn btn-outline-danger btn-sm';
            excluir.textContent = 'Excluir';
            excluir.addEventListener('click', function() {
                if (!confirm('Excluir esta mensagem do navegador?')) return;
                try {
                    excluirMensagem(mensagem.id);
                    if (document.getElementById('mensagem-id').value === mensagem.id) limparEdicao();
                    atualizarPainel();
                    mostrarAviso(avisoPainel, 'Mensagem excluída.');
                } catch (erro) { mostrarAviso(avisoPainel, erro.message, true); }
            });
            acoes.append(editar, excluir);
            artigo.append(titulo, remetente, texto, data, acoes);
            lista.append(artigo);
        });
    } catch (erro) { mostrarAviso(avisoPainel, erro.message, true); }
}

function abrirPainel() {
    painel.hidden = false;
    atualizarPainel();
    painel.scrollIntoView({ behavior: 'smooth' });
}

document.addEventListener('keydown', function(evento) {
    if (evento.ctrlKey && evento.shiftKey && evento.key.toLowerCase() === 'm') {
        evento.preventDefault();
        abrirPainel();
    }
});
if (new URLSearchParams(location.search).get('painel') === 'mensagens') abrirPainel();
document.getElementById('fechar-painel').addEventListener('click', function() { painel.hidden = true; });
document.getElementById('cancelar-edicao').addEventListener('click', limparEdicao);
formularioPainel.addEventListener('submit', function(evento) {
    evento.preventDefault();
    try {
        const id = document.getElementById('mensagem-id').value;
        const dados = dadosFormulario(formularioPainel);
        if (id) editarMensagem(id, dados);
        else cadastrarMensagem(dados, 'local');
        limparEdicao();
        atualizarPainel();
        mostrarAviso(avisoPainel, 'Mensagem salva.');
    } catch (erro) { mostrarAviso(avisoPainel, erro.message, true); }
});
window.addEventListener('storage', function(evento) {
    if (evento.key === chaveMensagens && !painel.hidden) atualizarPainel();
});
