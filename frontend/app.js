const API = '/api';
const listEl = document.getElementById('list');
const newTitleEl = document.getElementById('newTitle');
const btnAdd = document.getElementById('btnAdd');
const statusEl = document.getElementById('status');

function setStatus(msg) {
  statusEl.textContent = msg || '';
}

async function fetchJSON(url, options) {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.message || res.statusText);
  }
  return res.json();
}

async function loadTodos() {
  setStatus('Loading...');
  try {
    const todos = await fetchJSON(`${API}/todos`);
    render(todos);
    setStatus(`Loaded ${todos.length} items`);
  } catch (e) {
    setStatus(`Error: ${e.message}`);
  }
}

function render(todos) {
  listEl.innerHTML = '';
  for (const t of todos) {
    const li = document.createElement('li');
    li.className = 'item';

    const checkbox = document.createElement('input');
    checkbox.type = 'checkbox';
    checkbox.checked = t.done;
    checkbox.addEventListener('change', () => toggleDone(t));

    const title = document.createElement('div');
    title.className = 'title' + (t.done ? ' done' : '');
    title.textContent = t.title;

    const actions = document.createElement('div');
    actions.className = 'actions';

    const btnEdit = document.createElement('button');
    btnEdit.textContent = 'Edit';
    btnEdit.addEventListener('click', () => editTitle(t));

    const btnDel = document.createElement('button');
    btnDel.textContent = 'Delete';
    btnDel.addEventListener('click', () => remove(t));

    actions.appendChild(btnEdit);
    actions.appendChild(btnDel);

    li.appendChild(checkbox);
    li.appendChild(title);
    li.appendChild(actions);

    listEl.appendChild(li);
  }
}

async function addTodo() {
  const title = (newTitleEl.value || '').trim();
  if (!title) return;
  setStatus('Creating...');
  try {
    await fetchJSON(`${API}/todos`, {
      method: 'POST',
      body: JSON.stringify({ title }),
    });
    newTitleEl.value = '';
    await loadTodos();
  } catch (e) {
    setStatus(`Error: ${e.message}`);
  }
}

async function toggleDone(t) {
  setStatus('Updating...');
  try {
    await fetchJSON(`${API}/todos/${t.id}`, {
      method: 'PUT',
      body: JSON.stringify({ done: !t.done }),
    });
    await loadTodos();
  } catch (e) {
    setStatus(`Error: ${e.message}`);
  }
}

async function editTitle(t) {
  const title = prompt('Edit title:', t.title);
  if (title === null) return;
  const v = title.trim();
  if (!v) return;
  setStatus('Updating...');
  try {
    await fetchJSON(`${API}/todos/${t.id}`, {
      method: 'PUT',
      body: JSON.stringify({ title: v }),
    });
    await loadTodos();
  } catch (e) {
    setStatus(`Error: ${e.message}`);
  }
}

async function remove(t) {
  if (!confirm('Delete this item?')) return;
  setStatus('Deleting...');
  try {
    await fetchJSON(`${API}/todos/${t.id}`, { method: 'DELETE' });
    await loadTodos();
  } catch (e) {
    setStatus(`Error: ${e.message}`);
  }
}

btnAdd.addEventListener('click', addTodo);
newTitleEl.addEventListener('keydown', (e) => {
  if (e.key === 'Enter') addTodo();
});

loadTodos();
