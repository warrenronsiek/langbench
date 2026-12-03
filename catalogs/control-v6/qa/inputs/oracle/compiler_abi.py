"""Evaluator-only integer ABI catalog; the same specification is public in COMPILER_ABI.md."""
VERSION = 1
OPCODES = {
    'TICK':0, 'INT':1, 'BOOL':2, 'UNIT':3, 'RAW_LOCAL':4, 'RAW_ENV':5,
    'UNBOX':6, 'BOX':7, 'STORE_LOCAL':8, 'STORE_BOX_LOCAL':9, 'STORE_BOX_ENV':10,
    'UNBOUND':11, 'MAKE_CLOSURE':12, 'CALL':13, 'PAIR':14, 'FIRST':15, 'SECOND':16,
    'REF_NEW':17, 'REF_READ':18, 'REF_WRITE':19, 'BRANCH_FALSE':20, 'JUMP':21,
    'DROP':22, 'EMIT':23, 'ADD':24, 'SUB':25, 'MUL':26, 'LT':27, 'EQ':28,
    'NOT':29, 'RETURN':30, 'ALLOC_BOX_LOCAL':31,
}
