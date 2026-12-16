
# Patterns that identify potentially useful personal information.

CANDIDATE_PATTERNS = [
    # English: preferences and interests
    r"\bmy favorite\b",
    r"\bi prefer\b",
    r"\bi like\b",
    r"\bi love\b",
    r"\bi dislike\b",
    r"\bi hate\b",
    r"\bi enjoy\b",

    # English: work, studies and goals
    r"\bi work at\b",
    r"\bi work as\b",
    r"\bi study\b",
    r"\bi am studying\b",
    r"\bmy goal\b",
    r"\bi want to\b",
    r"\bi always\b",
    r"\bi usually\b",

    # English: personal experiences
    r"\bi have been to\b",
    r"\bi've been to\b",
    r"\bi visited\b",
    r"\bi went to\b",
    r"\bi traveled to\b",
    r"\bi travelled to\b",
    r"\bi was born\b",
    r"\bi used to\b",

    # Portuguese: preferences and interests
    r"\beu prefiro\b",
    r"\beu gosto de\b",
    r"\beu adoro\b",
    r"\beu odeio\b",
    r"\beu curto\b",
    r"\beu me interesso por\b",

    # Portuguese: work, studies and goals
    r"\beu trabalho\b",
    r"\beu estudo\b",
    r"\bestou estudando\b",
    r"\bmeu objetivo\b",
    r"\bminha meta\b",
    r"\beu quero\b",
    r"\beu sempre\b",
    r"\beu geralmente\b",

    # Portuguese: personal experiences
    r"\beu já fui\b",
    r"\bjá fui\b",
    r"\beu visitei\b",
    r"\bjá visitei\b",
    r"\beu viajei\b",
    r"\bjá viajei\b",
    r"\beu nasci\b",
    r"\beu costumava\b",

    # Explicit memory-related statements
    r"\bremember that\b",
    r"\bplease remember\b",
    r"\blembre-se\b",
    r"\blembre que\b",
    r"\bguarde que\b",

    # Japanese
    r"好きです",
    r"が好き",
    r"が嫌い",
    r"勉強しています",
    r"働いています",
    r"目標です",
    r"行ったことがあります",
]

EXPLICIT_PATTERNS = [
    # English
    r"\bremember that\b",
    r"\bplease remember\b",
    r"\bremember this\b",
    r"\bdon't forget\b",
    r"\bkeep in mind\b",

    # Portuguese
    r"\blembre-se de que\b",
    r"\blembre-se\b",
    r"\blembre que\b",
    r"\bguarde que\b",
    r"\bnão se esqueça\b",
    r"\bnao se esqueca\b",

    # Japanese
    r"覚えておいて",
    r"忘れないで",
]
