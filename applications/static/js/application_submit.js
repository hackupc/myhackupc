// Sends the application form without leaving the page, so the files already chosen (the CV) are kept in
// the browser when the server finds an error. Without JS the form is submitted as usual.
$(document).ready(function () {
    var MESSAGES = {
        en: {
            sending: 'Sending...',
            session: 'We could not verify your session. Log in again in another tab, come back to this one and ' +
                'submit the form again. Your answers are still here.',
            too_large: 'This file is too big: the maximum size is {max}MB. Choose a smaller one.',
            network: 'We could not send your application. Check your connection and try again. ' +
                'If you have moved or edited your CV since you chose it, choose it again.',
            server: 'Something went wrong on our side and your application was not saved. Your answers are still ' +
                'here: please try again in a few minutes, and contact us if it keeps failing.'
        },
        es: {
            sending: 'Enviando...',
            session: 'No hemos podido verificar tu sesión. Vuelve a iniciar sesión en otra pestaña, regresa a esta y ' +
                'envía el formulario de nuevo. Tus respuestas siguen aquí.',
            too_large: 'Este archivo pesa demasiado: el máximo son {max}MB. Elige uno más pequeño.',
            network: 'No hemos podido enviar tu solicitud. Comprueba tu conexión y vuelve a intentarlo.',
            server: 'Algo ha fallado por nuestra parte y tu solicitud no se ha guardado. Tus respuestas siguen ' +
                'aquí: inténtalo de nuevo en unos minutos y escríbenos si sigue fallando.'
        }
    };
    var form = document.getElementById('signup_form');
    var button = form.querySelector('button[type=submit]');
    if (!button) return; // read only application

    var messages = MESSAGES[form.dataset.lang] || MESSAGES.en;
    var button_text = button.textContent;
    var general_error = $('#error_message');
    var sending = false;

    function set_sending(value) {
        sending = value;
        button.disabled = value;
        button.textContent = value ? messages.sending : button_text;
    }

    function clear_errors(container) {
        container.find('.server-error').each(function () {
            $(this).closest('.form-group').removeClass('has-error');
        }).remove();
    }

    function get_inputs(name) {
        return $(form.elements).filter(function () {
            return this.name === name;
        });
    }

    // Same markup as the errors rendered by the server: before the help text of the field
    function show_field_errors(group, name, errors) {
        var elements = errors.map(function (error) {
            return $('<div class="help-block server-error"></div>').attr('data-field', name).text(error)[0];
        });
        group.children('span.help-block').hide(); // live check of the phone, it says the same
        var help_text = group.children('div.help-block').first();
        if (help_text.length) {
            help_text.before(elements);
        } else {
            group.append(elements);
        }
        group.addClass('has-error');
    }

    function show_general_errors(errors) {
        general_error.empty().append(errors.map(function (error) {
            return $('<div></div>').text(error)[0];
        })).show();
    }

    function go_to_first_error() {
        var first = $(form).find('.server-error').first();
        var target = first.length ? get_inputs(first.attr('data-field'))[0] : general_error[0];
        (first[0] || target).scrollIntoView({block: 'center'});
        target.focus({preventScroll: true});
    }

    function show_errors(errors) {
        var general = [];
        Object.keys(errors).forEach(function (name) {
            var group = get_inputs(name).first().closest('.form-group');
            if (group.is(':visible')) {
                show_field_errors(group, name, errors[name]);
                return;
            }
            // Hidden field, or error of the whole form
            var label = group.children('label').text().trim() || (name === '__all__' ? '' : name.replace(/_/g, ' '));
            errors[name].forEach(function (error) {
                general.push(label ? label + ': ' + error : error);
            });
        });
        if (general.length) show_general_errors(general);
        go_to_first_error();
    }

    // Logging in again in another tab changes the CSRF token, so take the current one.
    // The draft autosave also sends it, so do it as soon as the user is back in this tab
    function refresh_csrf_token() {
        var cookie = document.cookie.match(/(?:^|; )csrftoken=([^;]+)/);
        if (cookie) form.elements.csrfmiddlewaretoken.value = cookie[1];
    }
    window.addEventListener('focus', refresh_csrf_token);

    // The web server rejects big requests before Django can tell which file is the problem
    function get_too_large_errors(is_too_large) {
        var errors = {};
        var max_size = Number(form.dataset.maxUploadSize);
        $(form).find('input[type=file]').each(function () {
            if (this.files.length && is_too_large(this.files[0].size, max_size)) {
                errors[this.name] = [messages.too_large.replace('{max}', Math.floor(max_size / (1024 * 1024)))];
            }
        });
        return errors;
    }

    form.addEventListener('submit', function (event) {
        event.preventDefault();
        if (sending) return;

        clear_errors($(form));
        general_error.hide();
        var too_large = get_too_large_errors(function (size, max_size) { return size > max_size; });
        if (Object.keys(too_large).length) {
            show_errors(too_large);
            return;
        }
        refresh_csrf_token();
        var data = new FormData(form);
        set_sending(true);

        fetch(window.location.href, {
            method: 'POST',
            body: data,
            credentials: 'same-origin',
            headers: {'X-Requested-With': 'XMLHttpRequest', 'Accept': 'application/json'}
        }).then(function (response) {
            var is_json = (response.headers.get('Content-Type') || '').includes('application/json');
            if (is_json) return response.json();
            // The limit of the web server is for the whole request, so a file just below the maximum can be rejected
            if (response.status === 413 || response.url.includes('413_request_entity_too_large')) {
                var errors = get_too_large_errors(function () { return true; });
                return Object.keys(errors).length ? {errors: errors} : {failure: messages.server};
            }
            // An expired session redirects to the login page or is forbidden, as a wrong CSRF token
            return {failure: response.redirected || response.status === 403 ? messages.session : messages.server};
        }).catch(function () {
            return {failure: messages.network};
        }).then(function (result) {
            if (result.redirect) {
                // Keep the button disabled until the next page loads
                window.location.assign(result.redirect);
                return;
            }
            set_sending(false);
            show_errors(result.errors || {__all__: [result.failure]});
        });
    });

    // An error disappears as soon as its field changes
    $(form).on('input change', '.form-group', function () {
        clear_errors($(this));
    });

    // Going back to this page after sending the form restores it as it was, with the button disabled
    window.addEventListener('pageshow', function (event) {
        if (event.persisted) set_sending(false);
    });
});
