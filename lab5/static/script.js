// document.getElementById('deleteModal').addEventListener('show.bs.modal', function(event) {
//     const button = event.relatedTarget;
//     const userId = button.getAttribute('data-user-id');
//     const userName = button.getAttribute('data-user-name');
    
//     document.getElementById('userName').textContent = userName;
//     document.getElementById('deleteForm').action = `/users/${userId}/delete`;
// });


// document.querySelectorAll('form').forEach(form => {
//     if (form.method.toLowerCase() === 'post') {
//         const csrfInput = document.createElement('input');
//         csrfInput.type = 'hidden';
//         csrfInput.name = 'csrf_token';
//         csrfInput.value = document.querySelector('meta[name="csrf-token"]').content;
//         form.appendChild(csrfInput);
//     }
// });

// $.ajaxSetup({
//     beforeSend: function(xhr, settings) {
//         if (!/^(GET|HEAD|OPTIONS|TRACE)$/i.test(settings.type)) {
//             xhr.setRequestHeader("X-CSRFToken", $('meta[name="csrf-token"]').attr('content'));
//         }
//     }
// });