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

function displayError(element, errors) {
  const existingError = element.querySelector('.errorlist');
  if (existingError) {
    existingError.remove();
  }

  const errorMessage = document.createElement('p');
  if (Object.values(errors).length != 0) {
    for (const error of Object.values(errors)) {
      errorMessage.textContent += error;
    }
  }
  else {
    errorMessage.textContent = errors.message
  }
  
  errorMessage.classList.add('errorlist');
  element.append(errorMessage)
}

function createWrapperAfter(target) {
  const wrapper = document.createElement('div');
  wrapper.classList.add('error-wrapper');
  target.after(wrapper);
  return wrapper;
}