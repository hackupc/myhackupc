// Case and accent insensitive matching for typeahead suggestions.
// Must be loaded after lib/typeahead.min.js.
function normalize_text(str) {
    return str.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
}

$.fn.typeahead.Constructor.defaults.matcher = function (item) {
    return normalize_text(this.displayText(item)).indexOf(normalize_text(this.query)) !== -1;
};

// Suggestions starting with the query go first, ignoring case and accents
$.fn.typeahead.Constructor.defaults.sorter = function (items) {
    var query = normalize_text(this.query);
    var begins = [], others = [];
    for (var i = 0; i < items.length; i++) {
        if (normalize_text(this.displayText(items[i])).indexOf(query) === 0) {
            begins.push(items[i]);
        } else {
            others.push(items[i]);
        }
    }
    return begins.concat(others);
};
