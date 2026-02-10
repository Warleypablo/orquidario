// ══════════════════════════════════════════════════════
// Estado da página
// ══════════════════════════════════════════════════════
let clienteAtual = '';
let produtosCache = [];
let clienteEditandoNome = '';

// ══════════════════════════════════════════════════════
// Inicialização
// ══════════════════════════════════════════════════════
document.addEventListener('DOMContentLoaded', () => {
    carregarClientes();
    carregarProdutos();
    carregarResumo();

    document.getElementById('buscaCliente').addEventListener('input', debounce(filtrarClientes, 300));
    document.getElementById('buscaProduto').addEventListener('input', debounce(filtrarProdutos, 300));
    document.getElementById('selectCliente').addEventListener('change', onClienteSelecionado);

    // Enter nos inputs de busca
    document.getElementById('buscaCliente').addEventListener('keydown', e => {
        if (e.key === 'Enter') filtrarClientes();
    });
    document.getElementById('buscaProduto').addEventListener('keydown', e => {
        if (e.key === 'Enter') filtrarProdutos();
    });

    // Enter no modal novo cliente
    document.getElementById('inputNovoCliente').addEventListener('keydown', e => {
        if (e.key === 'Enter') salvarNovoCliente();
    });
    // Enter no modal editar cliente
    document.getElementById('inputEditarCliente').addEventListener('keydown', e => {
        if (e.key === 'Enter') salvarEditarCliente();
    });
});

// ══════════════════════════════════════════════════════
// Utilitários
// ══════════════════════════════════════════════════════
function debounce(fn, ms) {
    let timer;
    return (...args) => {
        clearTimeout(timer);
        timer = setTimeout(() => fn(...args), ms);
    };
}

function formatarRS(valor) {
    return valor.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
}

function confirmar(titulo, texto, callback) {
    document.getElementById('modalConfirmarTitulo').textContent = titulo;
    document.getElementById('modalConfirmarTexto').textContent = texto;
    const btn = document.getElementById('btnConfirmarAcao');
    const modal = new bootstrap.Modal(document.getElementById('modalConfirmar'));
    // Remover listeners anteriores
    const newBtn = btn.cloneNode(true);
    btn.parentNode.replaceChild(newBtn, btn);
    newBtn.addEventListener('click', () => {
        modal.hide();
        callback();
    });
    modal.show();
}

// ══════════════════════════════════════════════════════
// Clientes
// ══════════════════════════════════════════════════════
async function carregarClientes(busca = '') {
    try {
        const url = busca ? `/api/clientes?busca=${encodeURIComponent(busca)}` : '/api/clientes';
        const data = await apiFetch(url);
        const select = document.getElementById('selectCliente');
        const valorAtual = select.value;
        select.innerHTML = '<option value="">Selecione um cliente...</option>';
        data.clientes.forEach(nome => {
            const opt = document.createElement('option');
            opt.value = nome;
            opt.textContent = nome;
            select.appendChild(opt);
        });
        if (valorAtual && data.clientes.includes(valorAtual)) {
            select.value = valorAtual;
        }
    } catch (e) { /* erro já tratado */ }
}

function filtrarClientes() {
    const busca = document.getElementById('buscaCliente').value.trim();
    carregarClientes(busca);
}

function onClienteSelecionado() {
    const nome = document.getElementById('selectCliente').value;
    if (!nome) return;
    clienteAtual = nome;
    document.getElementById('clienteAtual').textContent = nome;
    carregarItensCliente(nome);
}

function abrirModalNovoCliente() {
    document.getElementById('inputNovoCliente').value = '';
    new bootstrap.Modal(document.getElementById('modalNovoCliente')).show();
    setTimeout(() => document.getElementById('inputNovoCliente').focus(), 300);
}

async function salvarNovoCliente() {
    const nome = document.getElementById('inputNovoCliente').value.trim();
    if (!nome) {
        showAlert('Nome do cliente e obrigatorio.', 'warning');
        return;
    }
    try {
        await apiFetch('/api/clientes', {
            method: 'POST',
            body: JSON.stringify({ nome })
        });
        bootstrap.Modal.getInstance(document.getElementById('modalNovoCliente')).hide();
        showAlert(`Cliente '${nome}' cadastrado!`, 'success');
        await carregarClientes();
        document.getElementById('selectCliente').value = nome;
        onClienteSelecionado();
    } catch (e) { /* erro já tratado */ }
}

function abrirModalEditarCliente() {
    const nome = document.getElementById('selectCliente').value;
    if (!nome) {
        showAlert('Selecione um cliente para editar.', 'warning');
        return;
    }
    clienteEditandoNome = nome;
    document.getElementById('inputEditarCliente').value = nome;
    new bootstrap.Modal(document.getElementById('modalEditarCliente')).show();
    setTimeout(() => document.getElementById('inputEditarCliente').focus(), 300);
}

async function salvarEditarCliente() {
    const novoNome = document.getElementById('inputEditarCliente').value.trim();
    if (!novoNome) {
        showAlert('Nome e obrigatorio.', 'warning');
        return;
    }
    if (novoNome === clienteEditandoNome) {
        bootstrap.Modal.getInstance(document.getElementById('modalEditarCliente')).hide();
        return;
    }
    try {
        await apiFetch(`/api/clientes/${encodeURIComponent(clienteEditandoNome)}`, {
            method: 'PUT',
            body: JSON.stringify({ novo_nome: novoNome })
        });
        bootstrap.Modal.getInstance(document.getElementById('modalEditarCliente')).hide();
        showAlert(`Cliente atualizado para '${novoNome}'.`, 'success');
        if (clienteAtual === clienteEditandoNome) {
            clienteAtual = novoNome;
            document.getElementById('clienteAtual').textContent = novoNome;
        }
        await carregarClientes();
        document.getElementById('selectCliente').value = novoNome;
        carregarResumo();
    } catch (e) { /* erro já tratado */ }
}

function confirmarRemoverCliente() {
    const nome = document.getElementById('selectCliente').value;
    if (!nome) {
        showAlert('Selecione um cliente para remover.', 'warning');
        return;
    }
    confirmar('Remover Cliente', `Tem certeza que deseja remover o cliente "${nome}"?`, async () => {
        try {
            await apiFetch(`/api/clientes/${encodeURIComponent(nome)}`, { method: 'DELETE' });
            showAlert(`Cliente '${nome}' removido.`, 'success');
            if (clienteAtual === nome) {
                clienteAtual = '';
                document.getElementById('clienteAtual').textContent = '-';
                limparTabela();
            }
            await carregarClientes();
        } catch (e) { /* erro já tratado */ }
    });
}

// ══════════════════════════════════════════════════════
// Produtos
// ══════════════════════════════════════════════════════
async function carregarProdutos(busca = '') {
    try {
        const url = busca ? `/api/produtos?busca=${encodeURIComponent(busca)}` : '/api/produtos';
        const data = await apiFetch(url);
        produtosCache = data.produtos;
        const select = document.getElementById('selectProduto');
        const valorAtual = select.value;
        select.innerHTML = '<option value="">Selecione um produto...</option>';
        data.produtos.forEach(p => {
            const opt = document.createElement('option');
            opt.value = p.codigo;
            opt.textContent = `${p.codigo} - ${p.descricao} (${formatarRS(p.valor)})`;
            select.appendChild(opt);
        });
        if (valorAtual) {
            select.value = valorAtual;
        }
    } catch (e) { /* erro já tratado */ }
}

function filtrarProdutos() {
    const busca = document.getElementById('buscaProduto').value.trim();
    carregarProdutos(busca);
}

function abrirModalNovoProduto() {
    document.getElementById('inputNovoProdCod').value = '';
    document.getElementById('inputNovoProdDesc').value = '';
    document.getElementById('inputNovoProdValor').value = '';
    new bootstrap.Modal(document.getElementById('modalNovoProduto')).show();
    setTimeout(() => document.getElementById('inputNovoProdCod').focus(), 300);
}

async function salvarNovoProduto() {
    const cod = document.getElementById('inputNovoProdCod').value.trim();
    const desc = document.getElementById('inputNovoProdDesc').value.trim();
    const valor = parseFloat(document.getElementById('inputNovoProdValor').value);

    if (!cod || !desc) {
        showAlert('Preencha codigo e descricao.', 'warning');
        return;
    }
    if (isNaN(valor) || valor <= 0) {
        showAlert('Valor deve ser maior que zero.', 'warning');
        return;
    }
    try {
        await apiFetch('/api/produtos', {
            method: 'POST',
            body: JSON.stringify({ codigo: cod, descricao: desc, valor })
        });
        bootstrap.Modal.getInstance(document.getElementById('modalNovoProduto')).hide();
        showAlert(`Produto '${desc}' cadastrado!`, 'success');
        await carregarProdutos();
        document.getElementById('selectProduto').value = cod;
    } catch (e) { /* erro já tratado */ }
}

function abrirModalEditarProduto() {
    const cod = document.getElementById('selectProduto').value;
    if (!cod) {
        showAlert('Selecione um produto para editar.', 'warning');
        return;
    }
    const prod = produtosCache.find(p => p.codigo === cod);
    if (!prod) return;

    document.getElementById('inputEditProdCod').value = prod.codigo;
    document.getElementById('inputEditProdDesc').value = prod.descricao;
    document.getElementById('inputEditProdValor').value = prod.valor;
    new bootstrap.Modal(document.getElementById('modalEditarProduto')).show();
    setTimeout(() => document.getElementById('inputEditProdDesc').focus(), 300);
}

async function salvarEditarProduto() {
    const cod = document.getElementById('inputEditProdCod').value;
    const desc = document.getElementById('inputEditProdDesc').value.trim();
    const valor = parseFloat(document.getElementById('inputEditProdValor').value);

    if (!desc) {
        showAlert('Descricao e obrigatoria.', 'warning');
        return;
    }
    if (isNaN(valor) || valor <= 0) {
        showAlert('Valor deve ser maior que zero.', 'warning');
        return;
    }
    try {
        await apiFetch(`/api/produtos/${encodeURIComponent(cod)}`, {
            method: 'PUT',
            body: JSON.stringify({ descricao: desc, valor })
        });
        bootstrap.Modal.getInstance(document.getElementById('modalEditarProduto')).hide();
        showAlert(`Produto '${cod}' atualizado!`, 'success');
        await carregarProdutos();
    } catch (e) { /* erro já tratado */ }
}

function confirmarRemoverProduto() {
    const cod = document.getElementById('selectProduto').value;
    if (!cod) {
        showAlert('Selecione um produto para remover.', 'warning');
        return;
    }
    const prod = produtosCache.find(p => p.codigo === cod);
    const label = prod ? `${cod} - ${prod.descricao}` : cod;
    confirmar('Remover Produto', `Tem certeza que deseja remover "${label}"?`, async () => {
        try {
            await apiFetch(`/api/produtos/${encodeURIComponent(cod)}`, { method: 'DELETE' });
            showAlert(`Produto '${cod}' removido.`, 'success');
            await carregarProdutos();
        } catch (e) { /* erro já tratado */ }
    });
}

// ══════════════════════════════════════════════════════
// Pedidos / Itens
// ══════════════════════════════════════════════════════
async function carregarItensCliente(nome) {
    try {
        const data = await apiFetch(`/api/pedidos/${encodeURIComponent(nome)}`);
        renderizarTabela(data.itens);
        document.getElementById('totalCliente').textContent = formatarRS(data.total);
    } catch (e) { /* erro já tratado */ }
}

function renderizarTabela(itens) {
    const tbody = document.getElementById('tabelaItens');
    tbody.innerHTML = '';
    if (!itens || itens.length === 0) {
        tbody.innerHTML = `
            <tr id="semItens">
                <td colspan="6" class="text-center text-muted py-4">
                    <i class="bi bi-inbox fs-1 d-block mb-2"></i>
                    Nenhum item neste pedido
                </td>
            </tr>`;
        return;
    }
    itens.forEach((item, idx) => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td><span class="badge bg-secondary">${item.cod_prod}</span></td>
            <td>${item.descricao}</td>
            <td class="text-end">${formatarRS(item.valor_unit)}</td>
            <td class="text-center">${item.qtd}</td>
            <td class="text-end fw-bold">${formatarRS(item.total)}</td>
            <td class="text-center">
                <button class="btn btn-sm btn-outline-danger" onclick="confirmarRemoverItem(${idx})"
                        title="Remover item">
                    <i class="bi bi-x-lg"></i>
                </button>
            </td>`;
        tbody.appendChild(tr);
    });
}

function limparTabela() {
    document.getElementById('tabelaItens').innerHTML = `
        <tr id="semItens">
            <td colspan="6" class="text-center text-muted py-4">
                <i class="bi bi-inbox fs-1 d-block mb-2"></i>
                Selecione um cliente para ver seus itens
            </td>
        </tr>`;
    document.getElementById('totalCliente').textContent = 'R$ 0,00';
}

async function adicionarItem() {
    if (!clienteAtual) {
        showAlert('Selecione um cliente primeiro.', 'warning');
        return;
    }
    const codProd = document.getElementById('selectProduto').value;
    if (!codProd) {
        showAlert('Selecione um produto.', 'warning');
        return;
    }
    const qtd = parseInt(document.getElementById('inputQtd').value) || 0;
    if (qtd <= 0) {
        showAlert('Quantidade deve ser maior que zero.', 'warning');
        return;
    }

    try {
        const data = await apiFetch(`/api/pedidos/${encodeURIComponent(clienteAtual)}/itens`, {
            method: 'POST',
            body: JSON.stringify({ cod_prod: codProd, qtd })
        });
        showAlert(data.mensagem, 'success');
        await carregarItensCliente(clienteAtual);
        carregarResumo();
        document.getElementById('inputQtd').value = '1';
    } catch (e) { /* erro já tratado */ }
}

function confirmarRemoverItem(index) {
    confirmar('Remover Item', 'Tem certeza que deseja remover este item do pedido?', async () => {
        try {
            const data = await apiFetch(`/api/pedidos/${encodeURIComponent(clienteAtual)}/itens/${index}`, {
                method: 'DELETE'
            });
            showAlert('Item removido.', 'success');
            await carregarItensCliente(clienteAtual);
            carregarResumo();
        } catch (e) { /* erro já tratado */ }
    });
}

// ══════════════════════════════════════════════════════
// Resumo
// ══════════════════════════════════════════════════════
async function carregarResumo() {
    try {
        const data = await apiFetch('/api/pedidos/resumo');
        const container = document.getElementById('resumoPedidos');
        if (!data.resumo || data.resumo.length === 0) {
            container.innerHTML = '<div class="list-group-item text-muted text-center">Nenhum pedido registrado</div>';
            return;
        }
        container.innerHTML = '';
        data.resumo.forEach(r => {
            const item = document.createElement('a');
            item.href = '#';
            item.className = 'list-group-item list-group-item-action d-flex justify-content-between align-items-center';
            item.innerHTML = `
                <div>
                    <strong>${r.cliente}</strong>
                    <small class="text-muted ms-2">${r.qtd_itens} ite${r.qtd_itens === 1 ? 'm' : 'ns'}</small>
                </div>
                <span class="badge bg-primary rounded-pill">${formatarRS(r.total)}</span>`;
            item.addEventListener('click', e => {
                e.preventDefault();
                document.getElementById('selectCliente').value = r.cliente;
                onClienteSelecionado();
            });
            container.appendChild(item);
        });
    } catch (e) { /* erro já tratado */ }
}

// ══════════════════════════════════════════════════════
// Relatório
// ══════════════════════════════════════════════════════
function confirmarGerarRelatorio() {
    confirmar('Gerar Relatorio', 'Deseja gerar o relatorio final em Excel?', gerarRelatorio);
}

async function gerarRelatorio() {
    const dataLive = localStorage.getItem('dataLive') || new Date().toISOString().split('T')[0];
    try {
        const data = await apiFetch('/api/pedidos/relatorio', {
            method: 'POST',
            body: JSON.stringify({ data_live: dataLive })
        });
        showAlert(`${data.mensagem} Arquivo: ${data.arquivo}`, 'success', 0);
        // Oferecer download
        const link = document.createElement('a');
        link.href = '/api/pedidos/relatorio/download';
        link.download = data.arquivo;
        link.click();
    } catch (e) { /* erro já tratado */ }
}

function confirmarLimparSessao() {
    confirmar('Limpar Sessao', 'Isso vai apagar todos os pedidos da sessao atual. Deseja continuar?', async () => {
        try {
            await apiFetch('/api/pedidos/sessao', { method: 'DELETE' });
            showAlert('Sessao limpa com sucesso.', 'success');
            clienteAtual = '';
            document.getElementById('clienteAtual').textContent = '-';
            limparTabela();
            carregarResumo();
        } catch (e) { /* erro já tratado */ }
    });
}
