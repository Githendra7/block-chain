// Global State
let ACTIVE_PORT = 5000;
let pollingInterval;

// DOM Elements
const nodeSelector = document.getElementById('node-selector');
const blockchainContainer = document.getElementById('blockchain-container');
const txForm = document.getElementById('transaction-form');
const btnMine = document.getElementById('btn-mine');
const btnSync = document.getElementById('btn-sync');
const toastContainer = document.getElementById('toast-container');

// Base URL helper
const getBaseUrl = () => `http://127.0.0.1:${ACTIVE_PORT}`;

// --- Initialization ---
document.addEventListener('DOMContentLoaded', () => {
    // Initial fetch
    fetchLedger();

    // Setup polling every 3 seconds to keep UI live
    pollingInterval = setInterval(fetchLedger, 3000);
});

// --- Event Listeners ---

nodeSelector.addEventListener('change', (e) => {
    ACTIVE_PORT = e.target.value;
    showToast(`Switched perspective to Node ${ACTIVE_PORT}`, 'info');
    // Fetch immediately on switch
    fetchLedger();
});

txForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    const payload = {
        research_id: document.getElementById('research-id').value,
        researcher_name: document.getElementById('researcher-name').value,
        institution: document.getElementById('institution').value,
        event_type: document.getElementById('event-type').value,
        data_hash: document.getElementById('data-hash').value,
        remarks: document.getElementById('remarks').value
    };

    try {
        const response = await fetch(`${getBaseUrl()}/add_transaction`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await response.json();
        if (response.ok) {
            showToast(data.message, 'success');
            txForm.reset();
        } else {
            showToast(`Error: ${data.message}`, 'error');
        }
    } catch (err) {
        showToast(`Failed to connect to Node ${ACTIVE_PORT}`, 'error');
    }
});

btnMine.addEventListener('click', async () => {
    try {
        const response = await fetch(`${getBaseUrl()}/mine_block`, { method: 'POST' });
        const data = await response.json();

        if (response.ok) {
            showToast(`Block Mined! Hash: ${data.block.current_hash.substring(0, 8)}...`, 'success');
            fetchLedger(); // Refresh visualizer immediately
        } else {
            showToast(`Mining Failed: ${data.message}`, 'error');
        }
    } catch (err) {
        showToast(`Failed to contact Node ${ACTIVE_PORT}`, 'error');
    }
});

btnSync.addEventListener('click', async () => {
    try {
        // We use POST depending on backend allowing POST for /resolve_conflicts
        const response = await fetch(`${getBaseUrl()}/resolve_conflicts`, { method: 'POST' });
        const data = await response.json();

        showToast(data.message, response.ok ? 'info' : 'error');
        fetchLedger();
    } catch (err) {
        showToast(`Sync Failed on Node ${ACTIVE_PORT}`, 'error');
    }
});


// --- Core Render Logic ---

async function fetchLedger() {
    try {
        const response = await fetch(`${getBaseUrl()}/get_chain`);
        if (!response.ok) throw new Error('Network response was not ok');
        const data = await response.json();
        renderBlockchain(data.chain);
    } catch (err) {
        console.error('Fetch error:', err);
        blockchainContainer.innerHTML = `<div class="empty-state">Unable to connect to Node ${ACTIVE_PORT}. Is the python server running?</div>`;
    }
}

function renderBlockchain(chain) {
    if (!chain || chain.length === 0) {
        blockchainContainer.innerHTML = `<div class="empty-state">No blocks found on this node.</div>`;
        return;
    }

    // We render blocks in reverse order (newest at top)
    const reversedChain = [...chain].reverse();

    // Only re-render if something changed to prevent flashing
    // A robust app would use Virtualdom diffing, here we just do a string compare of the HTML
    const newHtml = reversedChain.map(block => buildBlockHTML(block)).join('');

    if (blockchainContainer.innerHTML !== newHtml) {
        blockchainContainer.innerHTML = newHtml;
    }
}

function buildBlockHTML(block) {
    // Format timestamp nicely
    const date = new Date(block.timestamp * 1000);
    const timeString = date.toLocaleString();

    // Render transactions inside block
    let txHtml = '';
    if (block.transactions && block.transactions.length > 0) {
        txHtml = `
            <div class="tx-container">
                <div class="tx-title">Transactions (${block.transactions.length})</div>
                ${block.transactions.map(tx => `
                    <div class="tx-item">
                        <div class="tx-field"><span class="tx-key">Event:</span> <span class="tx-val" style="color:var(--accent-primary)">${tx.event_type}</span></div>
                        <div class="tx-field"><span class="tx-key">Research ID:</span> <span class="tx-val">${tx.research_id}</span></div>
                        <div class="tx-field"><span class="tx-key">Author:</span> <span class="tx-val">${tx.researcher_name} (${tx.institution})</span></div>
                        <div class="tx-field"><span class="tx-key">Data Hash:</span> <span class="tx-val" style="font-family: monospace; font-size:11px">${tx.data_hash}</span></div>
                    </div>
                `).join('')}
            </div>
        `;
    } else {
        txHtml = `<div class="tx-container"><div class="tx-title" style="border:none; color:var(--text-secondary); font-style:italic">No Transactions (Genesis)</div></div>`;
    }

    return `
        <div class="block-card">
            <div class="block-header">
                <span class="block-index">BLOCK #${block.index}</span>
                <span class="block-time">${timeString}</span>
            </div>
            
            <div class="block-metrics">
                <div class="metric-row">
                    <span class="metric-label">Hash</span>
                    <span class="metric-value">${block.current_hash}</span>
                </div>
                <div class="metric-row">
                    <span class="metric-label">Previous Hash</span>
                    <span class="metric-value">${block.previous_hash}</span>
                </div>
                <div class="metric-row" style="grid-column: span 2;">
                    <span class="metric-label">PoW Nonce</span>
                    <span class="metric-value" style="color:var(--success-color)">${block.nonce}</span>
                </div>
            </div>
            
            ${txHtml}
        </div>
    `;
}

// --- UI Utilities ---

function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;

    // Choose icon based on type
    let icon = 'ℹ️';
    if (type === 'success') icon = '✅';
    if (type === 'error') icon = '❌';

    toast.innerHTML = `<span>${icon}</span> <div>${message}</div>`;

    toastContainer.appendChild(toast);

    // Auto remove after 3.5s
    setTimeout(() => {
        toast.classList.add('toast-fadeout');
        setTimeout(() => toast.remove(), 300); // Wait for fadeout animation
    }, 3500);
}
