def _column_order(key):
    indexed_key = list(enumerate(key))
    return [index for index, _ in sorted(indexed_key, key=lambda item: (item[1].casefold(), item[0]))]


def _column_lengths(text_length, column_count):
    if column_count <= 0:
        return []

    rows = (text_length + column_count - 1) // column_count
    remainder = text_length % column_count

    if remainder == 0:
        return [rows] * column_count

    lengths = []
    for column_index in range(column_count):
        if column_index < remainder:
            lengths.append(rows)
        else:
            lengths.append(rows - 1)

    return lengths


def columnar_transposition_encrypt(text, key):
    if not key:
        raise ValueError("A permutation key is required.")

    column_count = len(key)
    order = _column_order(key)
    output = []

    for column_index in order:
        output.extend(text[position] for position in range(column_index, len(text), column_count))

    return "".join(output)


def columnar_transposition_decrypt(text, key):
    if not key:
        raise ValueError("A permutation key is required.")

    column_count = len(key)
    order = _column_order(key)
    lengths = _column_lengths(len(text), column_count)
    columns = [""] * column_count
    cursor = 0

    for column_index in order:
        column_length = lengths[column_index]
        columns[column_index] = text[cursor:cursor + column_length]
        cursor += column_length

    rows = max((len(column) for column in columns), default=0)
    output = []

    for row_index in range(rows):
        for column_index in range(column_count):
            if row_index < len(columns[column_index]):
                output.append(columns[column_index][row_index])

    return "".join(output)


def double_transposition_encrypt(text, first_key, second_key):
    row_count = len(first_key)
    column_count = len(second_key)

    if row_count <= 0 or column_count <= 0:
        raise ValueError("Both permutation keys are required.")

    row_order = _column_order(first_key)
    column_order = _column_order(second_key)
    padding = row_count * column_count - len(text) % (row_count * column_count)
    if padding == row_count * column_count:
        padding = 0

    padded_text = text + ("x" * padding)
    output = []

    for block_start in range(0, len(padded_text), row_count * column_count):
        block = padded_text[block_start:block_start + row_count * column_count]
        matrix = [list(block[row_index * column_count:(row_index + 1) * column_count]) for row_index in range(row_count)]

        permuted_rows = [matrix[row_index] for row_index in row_order]
        permuted_matrix = []

        for row in permuted_rows:
            permuted_matrix.append([row[column_index] for column_index in column_order])

        for row in permuted_matrix:
            output.extend(row)

    return "".join(output)


def double_transposition_decrypt(text, first_key, second_key):
    row_count = len(first_key)
    column_count = len(second_key)

    if row_count <= 0 or column_count <= 0:
        raise ValueError("Both permutation keys are required.")

    row_order = _column_order(first_key)
    column_order = _column_order(second_key)
    inverse_row_order = [0] * row_count
    inverse_column_order = [0] * column_count

    for permutation_index, original_index in enumerate(row_order):
        inverse_row_order[original_index] = permutation_index

    for permutation_index, original_index in enumerate(column_order):
        inverse_column_order[original_index] = permutation_index

    output = []

    for block_start in range(0, len(text), row_count * column_count):
        block = text[block_start:block_start + row_count * column_count]
        matrix = [list(block[row_index * column_count:(row_index + 1) * column_count]) for row_index in range(row_count)]

        restored_rows = [None] * row_count
        for permuted_index, row_index in enumerate(row_order):
            restored_rows[row_index] = matrix[permuted_index]

        restored_matrix = []
        for row in restored_rows:
            restored_row = [None] * column_count
            for permuted_index, column_index in enumerate(column_order):
                restored_row[column_index] = row[permuted_index]
            restored_matrix.append(restored_row)

        for row in restored_matrix:
            output.extend(row)

    return "".join(output).rstrip("x")