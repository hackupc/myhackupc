import os
import re
from django.core.exceptions import ValidationError
from django.conf import settings

# Characters with the Unicode "Emoji" property, except digits, #, * and flag letters. The
# pictographic blocks are included whole, so emojis from future Unicode versions are valid too.
EMOJI_CHAR = (
    '[\u00a9\u00ae\u203c\u2049\u2122\u2139\u2194-\u2199\u21a9\u21aa\u231a\u231b\u2328\u23cf\u23e9-\u23f3'
    '\u23f8-\u23fa\u24c2\u25aa\u25ab\u25b6\u25c0\u25fb-\u25fe\u2600-\u2604\u260e\u2611\u2614\u2615\u2618\u261d'
    '\u2620\u2622\u2623\u2626\u262a\u262e\u262f\u2638-\u263a\u2640\u2642\u2648-\u2653\u265f\u2660\u2663\u2665'
    '\u2666\u2668\u267b\u267e\u267f\u2692-\u2697\u2699\u269b\u269c\u26a0\u26a1\u26a7\u26aa\u26ab\u26b0\u26b1'
    '\u26bd\u26be\u26c4\u26c5\u26c8\u26ce\u26cf\u26d1\u26d3\u26d4\u26e9\u26ea\u26f0-\u26f5\u26f7-\u26fa\u26fd'
    '\u2702\u2705\u2708-\u270d\u270f\u2712\u2714\u2716\u271d\u2721\u2728\u2733\u2734\u2744\u2747\u274c\u274e'
    '\u2753-\u2755\u2757\u2763\u2764\u2795-\u2797\u27a1\u27b0\u27bf\u2934\u2935\u2b05-\u2b07\u2b1b\u2b1c\u2b50'
    '\u2b55\u3030\u303d\u3297\u3299\U0001f004\U0001f0cf\U0001f170\U0001f171\U0001f17e\U0001f17f\U0001f18e'
    '\U0001f191-\U0001f19a\U0001f201\U0001f202\U0001f21a\U0001f22f\U0001f232-\U0001f23a\U0001f250\U0001f251'
    '\U0001f300-\U0001f64f\U0001f680-\U0001f6ff\U0001f7e0-\U0001f7eb\U0001f7f0\U0001f90c-\U0001f9ff'
    '\U0001fa70-\U0001faff]'
)
# An emoji may be followed by a variation selector or a skin tone
EMOJI_ELEMENT = EMOJI_CHAR + '[\ufe0f\U0001f3fb-\U0001f3ff]?'
SINGLE_EMOJI_REGEX = re.compile(
    '[0-9#*]\ufe0f?\u20e3'  # Keycaps
    '|[\U0001f1e6-\U0001f1ff]{2}'  # Country flags
    '|\U0001f3f4[\U000e0020-\U000e007e]+\U000e007f'  # Region flags (England, Scotland...)
    '|' + EMOJI_ELEMENT + '(?:\u200d' + EMOJI_ELEMENT + ')*'  # Everything else, with ZWJ sequences
)


def validate_emoji(value):
    if not SINGLE_EMOJI_REGEX.fullmatch(value):
        raise ValidationError('Please enter exactly one emoji.')


def validate_file_extension(value):
    (_, ext) = os.path.splitext(value.name)
    valid_extensions = getattr(settings, 'SUPPORTED_RESUME_EXTENSIONS', None)
    if valid_extensions and not ext.lower() in valid_extensions:
        raise ValidationError('Unsupported file extension.')


def validate_file_extension_size(value):
    (_, ext) = os.path.splitext(value.name)
    valid_extensions = getattr(settings, 'SUPPORTED_RESUME_EXTENSIONS', None)
    if valid_extensions and not ext.lower() in valid_extensions:
        raise ValidationError('Unsupported file extension.')
    elif value.size > settings.MAX_UPLOAD_SIZE:
        raise ValidationError(
            f'Please keep resume size under {settings.MAX_UPLOAD_SIZE / (1024 * 1024):.2f}MB. '
            f'Current filesize: {value.size / (1024 * 1024):.2f}MB'
        )
