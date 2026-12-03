"""Public scalar values for the fixed relational backend."""


def truth(value):return None if value is None else int(value!=0)


def unary(operator,value):
    if operator=='is_null':return int(value is None)
    if operator=='not':
        return None if value is None else 1-truth(value)
    raise ValueError('unsupported unary operator: '+operator)


def binary(operator,left,right):
    if operator in('and','or'):
        left,right=truth(left),truth(right)
        if operator=='and':
            if left==0 or right==0:return 0
            return None if left is None or right is None else 1
        if left==1 or right==1:return 1
        return None if left is None or right is None else 0
    if operator=='is_not_distinct':return int(left==right)
    if operator not in('add','sub','mul','eq','ne','lt','le','gt','ge'):raise ValueError('unsupported binary operator: '+operator)
    if left is None or right is None:return None
    if operator=='add':return left+right
    if operator=='sub':return left-right
    if operator=='mul':return left*right
    if operator=='eq':return int(left==right)
    if operator=='ne':return int(left!=right)
    if operator=='lt':return int(left<right)
    if operator=='le':return int(left<=right)
    if operator=='gt':return int(left>right)
    return int(left>=right)
