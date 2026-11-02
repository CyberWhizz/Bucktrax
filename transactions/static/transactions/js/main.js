document.addEventListener('DOMContentLoaded', () => {
  const csrftoken = getCookie('csrftoken');

  document.addEventListener('click', (event) => {
    const categoryList = document.querySelectorAll('.category-container');

    // Resets sidebar items when clicked outside the item
    resetItemVisibility(event, categoryList);

    const sidebar = event.target.closest('.sidebar');
    if (sidebar) {
      const container = event.target.closest('.category-container');
      if (!container) return;
      const button = container.querySelector('.new-category-btn, .new-subcategory-btn');
      if (!button) return;

      if (container && button.contains(event.target)) {
        showItemCreateForm(container);
      }

      if (event.target.className == 'del-btn') {
        if (confirm('Are you sure? This action cannot be undone.')) {
          deleteItem(csrftoken, event);
        }
      }

      if (event.target.className == 'edit-btn') {
        createEditForm(event.target);
      }
    }

    const modal = document.querySelector('.modal');
    const transaction = event.target.closest('.transaction');
    const form = modal.querySelector('.transaction-form');
    if (transaction) {
      if (event.target.className == 'tx-del-btn') {
        deleteTransaction(csrftoken, transaction);
        return;
      }

      modal.classList.add('visible');
      // add this attr so that sumbit listener knows which action to perform
      form.dataset.action = 'edit';
      form.dataset.txId = transaction.id;
      prepopulateEditForm(form, transaction.id);
    }

    const newTxBtn = event.target.closest('#add-tx-btn');
    if (newTxBtn) {
      modal.classList.add('visible');
      form.reset();
      form.dataset.action = 'create';
    }

    const closeBtn = event.target.closest('.close');
    if (closeBtn) {
      modal.classList.remove('visible');
    }

    const sidebarBtn = event.target.closest('#sidebar-btn');
    if (sidebarBtn) {
      const sidebar = document.querySelector('.sidebar');

      if (sidebarBtn.textContent == 'Manage categories') {
        sidebar.style.display = 'block';
        sidebarBtn.textContent = 'Hide categories'
      }
      else {
        sidebar.style.display = 'none';
        sidebarBtn.textContent = 'Manage categories'
      }
    }
  });

  document.addEventListener('submit', (event) => {
    event.preventDefault();
    const container = event.target.closest('.category-container');
    const form = event.target;

    if (form.matches('.new-category-form, .new-subcategory-form')) {
      if (!container) return
      createItem(csrftoken, container);
    }
    if (form.classList.contains('item-form')) {
      editItem(csrftoken, event);
    }
    if (form.classList.contains('transaction-form')) {
      if (form.dataset.action == 'create') {
        createTransaction(csrftoken, form); 
      }
      else if (form.dataset.action == 'edit') {  
        editTransaction(csrftoken, form);
        form.dataset.txId = '';
      }
      document.querySelector('.modal').classList.remove('visible');
    }
  })

  document.addEventListener('change', (event) => {
    changeTransactionForm(event.target);
  })
});


function createTransaction(csrftoken, form) {
  const flow = form.querySelector('#id_flow').value;
  const category = form.querySelector('#id_category').value;
  const subcategory = form.querySelector('#id_subcategory').value;
  const currency = form.querySelector('#id_currency').value;
  const amountOriginal = form.querySelector('#id_amount_original').value;
  const note = form.querySelector('#id_note').value;
  const date = form.querySelector('#id_date').value;

  fetch('/dashboard/transactions/create/', {
    method: 'POST',
        headers: {
      'X-CSRFToken': csrftoken,
      'Content-Type': 'application/json'
    },
    mode: 'same-origin',
    body: JSON.stringify({
      'flow': flow,
      'category': category,
      'subcategory': subcategory,
      'currency': currency,
      'amount_original': amountOriginal,
      'note': note,
      'date': date,
    })
  })
  .then(response => {
    if (!response.ok) {
      return response.json().then(errors => {
        throw errors;
      })
    }
    return response.json();
  })
  .then(data => {
    const div = document.createElement('div');
    div.classList.add('transaction');
    div.id = data['id'];
    const header = document.querySelector('.transactions-list').querySelector('h2');
    header.after(div);

    const span1 = document.createElement('span');
    span1.classList.add('date');
    const date = new Date(data['date']);
    const formattedDate = date.toLocaleDateString('en-US', {
      month: 'short',
      day: '2-digit',
      year: 'numeric'
    });
    span1.innerText = formattedDate;
    div.append(span1);

    const span2 = document.createElement('span');
    span2.classList.add('category');
    const cat_name = data['category_name'];
    span2.innerText = cat_name.charAt(0).toUpperCase() + cat_name.slice(1);
    if (data['subcategory']) {
      const subcat_name = data['subcategory_name'];
      span2.innerText += ' -> ' + subcat_name.charAt(0).toUpperCase() + subcat_name.slice(1);

    }
    div.append(span2);

    const span3 = document.createElement('span');
    if (data['flow'] == 'expense') {
      span3.classList.add('amount', 'expense');
      span3.innerText = `- ${data['amount_original']} ${data['currency']}`;
    }
    else {
      span3.classList.add('amount', 'income');
      span3.innerText = `+ ${data['amount_original']} ${data['currency']}`;
    }
    div.append(span3);

    if (data['note']) {
      const span4 = document.createElement('span');
      span4.classList.add('note');
      span4.innerText = data['note'];
      div.append(span4);
    }
  })
  .catch(errors => {
    console.error('Error:', errors);
    const wrapper = createWrapperAfter(document.getElementById('add-tx-btn'));
    displayError(wrapper, errors);
  })
}

function editTransaction(csrftoken, form) {
  const id = form.dataset.txId;
  const flow = form.querySelector('#id_flow').value;
  const category = form.querySelector('#id_category').value;
  const subcategory = form.querySelector('#id_subcategory').value;
  const currency = form.querySelector('#id_currency').value;
  const amountOriginal = form.querySelector('#id_amount_original').value;
  const note = form.querySelector('#id_note').value;
  const date = form.querySelector('#id_date').value;

  fetch(`/dashboard/transactions/${id}/edit/`, {
    method: 'PATCH',
    headers: {
      'X-CSRFToken': csrftoken,
      'Content-Type': 'application/json'
    },
    mode: 'same-origin',
    body: JSON.stringify({
      'id': id,
      'flow': flow,
      'category': category,
      'subcategory': subcategory,
      'currency': currency,
      'amount_original': amountOriginal,
      'note': note,
      'date': date
    })
  })
  .then(response => {
    if (!response.ok) {
      return response.json().then(errors => {
        throw errors;
      })
    }
    return response.json();
  })
  .then(data => {
    const tx = document.getElementById(id);

    const catName = data['category_name'];
    tx.querySelector('.category').innerText = catName.charAt(0).toUpperCase() + catName.slice(1);
    if (data['subcategory']) {
      const subcatName = data['subcategory_name'];
      tx.querySelector('.category').innerText += ' -> ' + subcatName.charAt(0).toUpperCase() + subcatName.slice(1);
    }

    const date = new Date(data['date']);
    const formattedDate = date.toLocaleDateString('en-US', {
      month: 'short',
      day: '2-digit',
      year: 'numeric'
    });
    tx.querySelector('.date').innerText = formattedDate;

    const amountSpan = tx.querySelector('.amount');
    let amount;
    if (data['flow'] == 'expense') {
      amount = `-${data['amount_original']} ${data['currency']}`;
      amountSpan.classList.replace('income', 'expense');
    }
    else {
      amount = `+${data['amount_original']} ${data['currency']}`;
      amountSpan.classList.replace('expense', 'income');
    }
    tx.querySelector('.amount').innerText = amount;
  })
  .catch(errors => {
    console.error('Error:', errors);
    const wrapper = createWrapperAfter(document.getElementById('add-tx-btn'));
    displayError(wrapper, errors);
  })
}

function deleteTransaction(csrftoken, tx) {
  fetch(`/dashboard/transactions/${tx.id}/delete/`, {
    method: 'DELETE',
    headers: {
      'X-CSRFToken': csrftoken,
      'Content-Type': 'application/json'
    },
    mode: 'same-origin'
  })
  .then(response => {
    if (!response.ok) {
      return response.json().then(errors => {
        throw errors;
      })
    }
    return response.json;
  })
  .then(() => {
    tx.remove();
  })
  .catch(errors => {
    console.error('Error:', errors);
    displayError(tx, errors);
  })
}


function changeTransactionForm(target) {
  const form = target.closest('form');
  const name = target.name;
  const value = target.value;
  updateSelectOptions(form, name, value);
}

function updateSelectOptions(form, name, value) {
  const nameMapping = {
    'flow': {
      'selector': '#id_category',
      'endpoint': `/dashboard/categories/by_flow/${value}/`
    },
    'category': {
      'selector': '#id_subcategory',
      'endpoint': `/dashboard/subcategories/by_category/${value}/`
    }
  }

  if (!(name in nameMapping)) {
    return;
  }

  return fetch(nameMapping[name]['endpoint'], {
    method: 'GET',
    headers: {'Content-Type': 'application/json'},
    mode: 'same-origin',
  })
  .then(response =>  {
    if (!response.ok) {
      return response.json().then(errors => {
        throw errors;
      })
    }
    return response.json();
  })
  .then(data => {
    const selectField = form.querySelector(nameMapping[name]['selector']);
    selectField.textContent = '';
    selectField.append(createFirstOption());

    data.forEach(optionData => {
      const option = document.createElement('option');
      option.value = optionData.id;
      option.textContent = optionData.name;
      selectField.append(option);
    })
  })
  .catch(errors => {
    console.error('Error:', errors);
  })
}

function createFirstOption() {
  const option = document.createElement('option');
  option.selected = true;
  option.value = '';
  option.textContent = '- Select an option -';
  return option;
}

function prepopulateEditForm(form, id) {
  fetch(`/dashboard/transactions/${id}/`, {
    method: 'GET',
    headers: {'Content-Type': 'application/json'},
    mode: 'same-origin'
  }).then(response => {
    if (!response.ok) {
      return response.json().then(errors => {
        throw errors;
      })
    }
    return response.json();
  })
  .then(data => {
    const wrapper = document.querySelector('.error-wrapper');
    if (wrapper) {
      wrapper.remove();
    }

    // set static values first
    form.querySelector('#id_date').value = data['date'];
    form.querySelector('#id_currency').value = data['currency'];
    form.querySelector('#id_amount_original').value = data['amount'];
    form.querySelector('#id_note').value = data['note'];

    // populate categories select based on the tx flow
    form.querySelector('#id_flow').value = data['flow'];
    updateSelectOptions(form, 'flow', data['flow'])
    .then(() => {
      // set select option to the tx category or to first option if deleted
      form.querySelector('#id_category').value = data['category'] ?? '';
      if (!data['category']) {
        // clear any leftover subcategory options if category was deleted
        const subcategorySelect = form.querySelector('#id_subcategory');
        subcategorySelect.textContent = '';
        subcategorySelect.append(createFirstOption());

        const error = new Error('This category was deleted');
        error.field = form.querySelector('#id_category').closest('p');
        throw error;
      }
      updateSelectOptions(form, 'category', data['category'])
      .then(() => {
        form.querySelector('#id_subcategory').value = data['subcategory'] ?? '';
        // subcategory can be optional but if the name exists then it was deleted
        if (!data['subcategory'] && data['subcategory_name']) {
          const error = new Error('This subcategory was deleted');
          error.field = form.querySelector('#id_subcategory').closest('p');
          throw error;
        }
      })
      .catch(errors => {
        console.error(errors);
        const wrapper = createWrapperAfter(errors.field);
        displayError(wrapper, errors.message);
      })
    })
    .catch(errors => {
      console.error(errors);
      const wrapper = createWrapperAfter(errors.field);
      displayError(wrapper, errors.message);
    })
  })
  .catch(errors => {
    console.error(errors);
    displayError(form, errors.message);
  })
}
