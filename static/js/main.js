document.querySelectorAll('input[type="password"]').forEach(input => {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'show-pass';
    button.textContent = 'Show password';
    button.setAttribute('aria-controls', input.id);
    button.addEventListener('click', () => {
        const show = input.type === 'password';
        input.type = show ? 'text' : 'password';
        button.textContent = show ? 'Hide password' : 'Show password';
    });
    input.after(button);
});
