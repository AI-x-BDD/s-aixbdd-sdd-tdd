"""共用驗收。未提供的層或鍵保持不可判定。"""
from controller import verdict

KEYS = tuple('Z%02d' % i for i in range(1, 15))


def evaluate(framework, adapter):
    def status(rows, key):
        observations = rows.get(key, [])
        if any(value is False for value in observations):
            return verdict(False)
        if observations and all(value is True for value in observations):
            return verdict(True)
        return verdict(None)

    matrix = {key: [status(framework, key), status(adapter, key)] for key in KEYS}
    return dict(matrix=matrix, eligible=all(pair == ['通過', '通過'] for pair in matrix.values()))
