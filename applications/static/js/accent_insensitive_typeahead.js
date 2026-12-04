// Case and accent insensitive matching for typeahead suggestions.
// Must be loaded after lib/typeahead.min.js.
function normalize_text(str) {
    return str.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
}

$.fn.typeahead.Constructor.defaults.matcher = function (item) {
    return normalize_text(this.displayText(item)).indexOf(normalize_text(this.query)) !== -1;
};
