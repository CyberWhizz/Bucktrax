function resetItemVisibility(event, categoryList) {
  categoryList.forEach(category => {
    const createForm = category.querySelector('.new-category-form, .new-subcategory-form');
    const createBtn = category.querySelector('.new-category-btn, .new-subcategory-btn');
    const isCreateFormClicked = createForm.contains(event.target);
    const isCreateBtnClicked = createBtn.contains(event.target);
    const editForm = category.querySelector('.item-form');
    const itemTitle = category.querySelector('.item-title.hidden, .title-container.hidden');

    const isClickedOutside = (
      !isCreateFormClicked && 
      !isCreateBtnClicked
    )

    if (isClickedOutside || editForm) {
      createForm.classList.remove('visible');
      createBtn.classList.remove('hidden');

      if (editForm && !editForm.contains(event.target)) {
        editForm.remove();
        itemTitle.classList.remove('hidden');
      }
    }
  });
}

function showItemCreateForm(item) {
  const form = item.querySelector('form');
  const button = item.querySelector('.new-category-btn, .new-subcategory-btn'); 
  const input = item.querySelector('#id_name');

  form.classList.add('visible');
  button.classList.add('hidden');

  if (input) {
    input.focus();
  }
}

function createEditForm(button) {
  // Finds which item the button belongs to (category or subcategory)
  // Then hides it and creates a form for editing instead
  const types = {
    'category': 'categories',
    'subcategory': 'subcategories'
  }

  const item = button.closest('[data-item-id]');
  const itemContainer = button.closest('.title-container, li.item-title');
  const itemType = types[button.dataset.itemType];
  const itemId = item.dataset.itemId;
  itemContainer.classList.add('hidden');

  const form = document.createElement('form');
  form.method = 'post';
  form.action = `/dashboard/${itemType}/${itemId}/edit/`;
  form.classList.add('item-form', 'visible');

  const title = itemContainer.firstElementChild.textContent.trim();
  form.innerHTML = `<input type="hidden" name="csrfmiddlewaretoken" value="${getCookie('csrftoken')}">`
  const input = document.createElement('input');
  input.type = 'text';
  input.name = 'name';
  input.maxLength = 50;
  input.required = true;
  input.id = 'id_name';
  input.value = title;
  input.dataset.title = title;
  form.appendChild(input);
  form.insertAdjacentHTML('beforeend', '<input type="submit" autocomplete="off" value=" + ">');

  itemContainer.after(form);
}

function createItem(csrftoken, element) {
  const types = {
    'category': 'categories',
    'subcategory': 'subcategories'
  };

  const form = element.querySelector('form');
  const button = element.querySelector('.new-category-btn, .new-subcategory-btn');
  const categoryId = element.dataset.itemId;
  const categoryFlow = element.closest('.category-list').dataset.categoryFlow;
  const itemType = button.dataset.itemType;

  fetch(`/dashboard/${types[itemType]}/create/`, {
    method: 'POST',
    headers: {
      'X-CSRFToken': csrftoken,
      'Content-Type': 'application/json'
    },
    mode: 'same-origin',
    body: JSON.stringify({
      'name': form.name.value,
      'category': categoryId,
      'type': categoryFlow
    })
  })
  .then(response => {
    if (!response.ok) {
      return response.json().then(errors => {
        throw errors;
      });
    }
    return response.json();
  })
  .then(data => {
    form.classList.toggle('visible');
    button.classList.toggle('hidden');

    if (button.dataset.itemType === 'category') {
      const categoryList = element.closest('.category-list');

      const newCategoryContainer = document.createElement('div');
      newCategoryContainer.classList.add('category-container');
      newCategoryContainer.dataset.itemId = data.id;

      const headerContainer = document.createElement('div');
      headerContainer.classList.add('title-container');

      const categoryHeader = document.createElement('h3');
      categoryHeader.textContent = form.name.value.charAt(0).toUpperCase() + form.name.value.slice(1);
      categoryHeader.classList.add('item-title');
      headerContainer.append(categoryHeader)
      addButtons(headerContainer, itemType);

      const categorySubcategories = document.createElement('ul');
      const button = document.createElement('button');
      button.classList.add('new-subcategory-btn');
      button.setAttribute('data-item-type', 'subcategory');
      button.textContent = '+ New subcategory';

      const subcategoryForm = document.createElement('form');
      subcategoryForm.method = 'post';
      subcategoryForm.classList.add('new-subcategory-form');
      subcategoryForm.innerHTML =
        `<input type="hidden" name="csrfmiddlewaretoken" value="${getCookie('csrftoken')}">
        <input type="text" name="name" maxlength="50" required="" id="id_name">
        <input type="submit" autocomplete="off" value=" + ">`;

      const lastCategory = element.closest('.new-category');
      newCategoryContainer.append(headerContainer);
      newCategoryContainer.append(categorySubcategories);
      newCategoryContainer.append(button);
      newCategoryContainer.append(subcategoryForm);
      categoryList.insertBefore(newCategoryContainer, lastCategory);

      form.name.value = '';
    }

    else {
      const newSubcategoryItem = document.createElement('li');
      const title = document.createElement('p');
      title.textContent = form.name.value.charAt(0).toUpperCase() + form.name.value.slice(1);
      newSubcategoryItem.append(title);
      newSubcategoryItem.dataset.itemId = data.id;
      newSubcategoryItem.classList.add('item-title');

      addButtons(newSubcategoryItem, itemType);

      const ul = element.querySelector('ul');
      ul.append(newSubcategoryItem);

      form.name.value = '';
    }
  }).
  catch(errors => {
    console.error('Error:', errors);
    let wrapper = document.querySelector('.error-wrapper');
    if (wrapper) {
      wrapper.remove();
    }
    wrapper = createWrapperAfter(form);
    displayError(wrapper, errors);
  })
}

function editItem(csrftoken, event) {
  const form = event.target;
  const header = form.previousElementSibling;
  const type = header.querySelector('span button').dataset.itemType;
  const url = form.action;
  const oldTitle = form.querySelector('[data-title]').dataset.title.toLowerCase();
  const newTitle = form.querySelector('#id_name').value.toLowerCase();

  if (oldTitle == newTitle) {
    form.remove();
    header.classList.remove('hidden');
    return;
  }

  fetch(`${url}`, {
    method: 'PATCH',
    headers: {
      'X-CSRFToken': csrftoken,
      'Content-Type': 'application/json'
    },
    mode: 'same-origin',
    body: JSON.stringify({
      'name': newTitle
    })
  })
  .then(response => {
    if (!response.ok) {
      return response.json()
      .then(errors => {
        throw errors;
      })
    }
    return response.json();
  })
  .then(data => {
    form.remove();
    const parent = header.parentElement;
    let headerTitle = header;
    if (parent.matches('div')) {
      parent.dataset.itemId = data['id'];
      headerTitle = headerTitle.querySelector('.item-title');
    }
    headerTitle.textContent = newTitle.charAt(0).toUpperCase() + newTitle.slice(1);
    header.classList.remove('hidden');
    addButtons(header, type);
  })
  .catch(errors => {
    console.error('Error:', errors);
    let wrapper = document.querySelector('.error-wrapper');
    if (wrapper) {
      wrapper.remove();
    }
    wrapper = createWrapperAfter(form);
    displayError(wrapper, errors);
  })
}

function deleteItem(csrftoken, event) {
  const types = {
    'category': 'categories',
    'subcategory': 'subcategories'
  }

  const item = event.target.closest('[data-item-id]');
  const itemType = types[event.target.dataset.itemType];
  const itemId = item.dataset.itemId;
  
  fetch(`/dashboard/${itemType}/${itemId}/delete/`, {
    method: 'DELETE',
    headers: {'X-CSRFToken': csrftoken},
    mode: 'same-origin'
  })
  .then(response => {
    if (!response.ok) {
      return response.json().then(errors => {
        throw errors;
      })
    }

    if (response.status == 204) {
      return null;
    }
    
    return response.json();
  })
  .then(() => {
    item.remove();
  }).
  catch(errors => {
    console.error('Error:', errors);
    let wrapper = document.querySelector('.error-wrapper');
    if (wrapper) {
      wrapper.remove();
    }
    wrapper = createWrapperAfter(item.closest('.title-container, .item-title'));
    displayError(wrapper, errors);
  })
}

function addButtons(element, level) {
  const span = document.createElement('span');

  const editBtn = document.createElement('button');
  editBtn.textContent = '🖊';
  editBtn.type = 'button';
  editBtn.classList.add('edit-btn');
  editBtn.dataset.itemType = level;
  span.append(editBtn);

  const delBtn = document.createElement('button');
  delBtn.textContent = '🗑';
  delBtn.type = 'button';
  delBtn.classList.add('del-btn');
  delBtn.dataset.itemType = level;
  span.append(delBtn);

  element.append(span);
}
