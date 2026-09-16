function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            // Does this cookie string begin with the name we want?
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}


document.addEventListener('DOMContentLoaded', () => {
  const csrftoken = getCookie('csrftoken');

  document.addEventListener('click', (event) => {
    const categoryList = document.querySelectorAll('.category-container');

    resetItemVisibility(event, categoryList);

    const container = event.target.closest('.category-container');
    if (!container) return;
    const button = container.querySelector('.new-category-btn, .new-subcategory-btn');
    if (!button) return;

    if (container && button.contains(event.target)) {
      toggleItem(event, container);
    }

    if (event.target.className == 'del-btn') {
      deleteItem(csrftoken, event);
    }

    if (event.target.className == 'edit-btn') {
      createForm(event);
    }
  });

  document.addEventListener('submit', (event) => {
    const container = event.target.closest('.category-container');
    const form = event.target;

    if (!container) return
    
    event.preventDefault();

    if (form.matches('.new-category-form, .new-subcategory-form')) {
      createItem(csrftoken, container);
    }
    if (form.classList.contains('item-form')) {
      editItem(csrftoken, event)
    }
  })
});

function toggleItem(event, item) {
  const form = item.querySelector('form');
  const button = item.querySelector('.new-category-btn, .new-subcategory-btn'); 
  const input = item.querySelector('#id_name');

  form.classList.add('visible');
  button.classList.add('hidden');

  if (input) {
    input.focus();
  }
}

function resetItemVisibility(event, categoryList) {
  categoryList.forEach(category => {
    const createForm = category.querySelector('.new-category-form, .new-subcategory-form');
    const createBtn = category.querySelector('.new-category-btn, .new-subcategory-btn');
    const isCreateFormClicked = createForm.contains(event.target);
    const isCreateBtnClicked = createBtn.contains(event.target);
    const editForm = category.querySelector('.item-form');
    const itemTitle = category.querySelector('.item-title.hidden');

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

function createItem(csrftoken, element) {
  const form = element.querySelector('form');
  const button = element.querySelector('.new-category-btn, .new-subcategory-btn');
  const categoryId = element.dataset.itemId;
  const categoryType = element.closest('.category-list').dataset.categoryType;
  const itemType = button.dataset.itemType;

  fetch(`/dashboard/${itemType}/create/`, {
    method: 'POST',
    headers: {
      'X-CSRFToken': csrftoken,
      'Content-Type': 'application/json'
    },
    mode: 'same-origin',
    body: JSON.stringify({
      'name': form.name.value,
      'category': categoryId,
      'type': categoryType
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
    form.classList.toggle('visible');
    button.classList.toggle('hidden');

    if (button.dataset.itemType === 'category') {
      const categoryList = element.closest('.category-list');

      const newCategoryContainer = document.createElement('div');
      newCategoryContainer.classList.add('category-container');
      newCategoryContainer.dataset.itemId = data.id;

      const categoryHeader = document.createElement('h2');
      categoryHeader.textContent = form.name.value.charAt(0).toUpperCase() + form.name.value.slice(1);
      categoryHeader.classList.add('item-title');

      addButtons(categoryHeader, itemType);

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
      newCategoryContainer.append(categoryHeader);
      newCategoryContainer.append(categorySubcategories);
      newCategoryContainer.append(button);
      newCategoryContainer.append(subcategoryForm);
      categoryList.insertBefore(newCategoryContainer, lastCategory);

      form.name.value = '';
    }

    else {
      const newSubcategoryItem = document.createElement('li');
      newSubcategoryItem.textContent = form.name.value.charAt(0).toUpperCase() + form.name.value.slice(1);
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
    displayError(element, errors)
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
    console.log(header)
    const parent = header.parentElement;
    if (parent.matches('div')) {
      parent.dataset.itemId = data['id']
    }
    header.textContent = newTitle.charAt(0).toUpperCase() + newTitle.slice(1);
    header.classList.remove('hidden');
    addButtons(header, type);
  })
  .catch(errors => {
    console.error('Error:', errors);
    displayError(event.target, errors);
  })
}

function deleteItem(csrftoken, event) {
  const item = event.target.closest('[data-item-id]');
  const itemType = event.target.dataset.itemType;
  const itemId = item.dataset.itemId;
  
  fetch(`/dashboard/${itemType}/${itemId}/delete/`, {
    method: 'DELETE',
    headers: {'X-CSRFToken': csrftoken},
    mode: 'same-origin'
  })
  .then(response => {
    if (!response.ok) {
      return response.json()
      .then(errors => {
        throw errors;
      })
    }

    if (response.status == 204) {
      return null;
    }
    
    return response.json();
  })
  .then(data => {
    item.remove();
  }).
  catch(errors => {
    console.error('Error:', errors);
    displayError(event.target, errors)
  })
}

function createForm(event) {
  let item = event.target.closest('[data-item-id]');
  if (item.className == 'category-container') {
    item = item.querySelector('h2');
  }
  const title = item.closest('.item-title').firstChild.textContent.trim();
  const itemType = event.target.dataset.itemType;
  let itemId = item.dataset.itemId;
  if (item.className == 'item-title') {
    itemId = item.closest('[data-item-id]').dataset.itemId;
  }
  item.classList.add('hidden');

  const form = document.createElement('form');
  form.method = 'post';
  form.action = `/dashboard/${itemType}/${itemId}/edit/`;
  form.classList.add('item-form', 'visible');
  form.innerHTML = 
    `<input type="hidden" name="csrfmiddlewaretoken" value="${getCookie('csrftoken')}">
    <input type="text" name="name" maxlength="50" required="" id="id_name" value="${title}" data-title="${title}"></input>
    <input type="submit" autocomplete="off" value=" + ">`;

  item.after(form);

  return title;
}

function displayError(element, errors) {
  // we need to set the wrapper to append the error
  // existing elements have buttons with item-id
  let wrapper = element.closest('[data-item-id]');
  if (!wrapper) {
    // if not found then it's a new item with a form
    wrapper = element.querySelector('form');
  }
  
  if (!wrapper) {
    console.error("Could not find the item wrapper.");
    return;
  }

  const existingError = wrapper.querySelector('.errorlist');
  if (existingError) {
    existingError.remove();
  }

  const errorMessage = document.createElement('p');
  for (const error of Object.values(errors)) {
    errorMessage.textContent += error;
  }
  errorMessage.classList.add('errorlist');
  console.log(element)
  if (element.tagName === 'BUTTON' && element.dataset.itemType === 'subcategory') {
    wrapper.after(errorMessage)
  }
  else {
    wrapper.append(errorMessage);
  }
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