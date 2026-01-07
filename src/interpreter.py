import numpy as np

from src.my_scanner import MyScanner
from src.my_parser import MyParser
from src.symbol_table import SymbolTable

import src.AST as AST
from src.visit import *

class Interpreter(object):

    def __init__(self):

        self.lexer = MyScanner()
        self.parser = MyParser()

        self.ops = {
            "+": lambda a, b: a + b,
            "-": lambda a, b: a - b,
            "*": lambda a, b: a * b,
            "/": lambda a, b: a / b,

            ".+": lambda A, B: A + B,
            ".-": lambda A, B: A - B,
            ".*": lambda A, B: A * B,
            "./": lambda A, B: A / B,

            "+=": lambda a, b: a + b,
            "-=": lambda a, b: a - b,
            "*=": lambda a, b: a * b,
            "/=": lambda a, b: a / b,

            "<": lambda a, b: a < b,
            "<=": lambda a, b: a <= b,
            ">": lambda a, b: a > b,
            ">=": lambda a, b: a >= b,
            "==": lambda a, b: a == b,
            "!=": lambda a, b: a != b
        }

        self.symbol_table = SymbolTable()

        self.loop_level = 0
    
    def __call__(self, filepath, **kwargs):
        with open(filepath, "r") as f:
            data = f.read()
        
        self.config = kwargs
        
        ast = self.parser.parse(self.lexer.tokenize(data))

        exit_code, result = self.visit(ast)

        if self.config["rp"]:
            print(f"Exit code: {exit_code}, Result: {result}")
        
        return result


    @on('node')
    def visit(self, node):
        pass

    @when(AST.StatementsNode)
    def visit(self, node):
        for stmt in node.statements:
            temp = self.visit(stmt)
            if isinstance(temp, tuple):
                flag, _ = temp
                if flag == 1 or flag == 2 or flag == 3:
                    return temp
        return (0, 0)

    @when(AST.BlankStatement)
    def visit(self, node):
        return (0, 0)

    # ==================================================================================================================
    # STATEMENTS
    # ==================================================================================================================

    @when(AST.AssignExpr)
    def visit(self, node):

        ref = self.visit(node.ref, False)
        op = node.op
        value = self.visit(node.value)

        if op != '=':
            current_value = self.visit(node.ref)
            value = self.ops[op](current_value, value)

        self.symbol_table.put(ref, value)

        return (0, 0)

    @when(AST.ForLoop)
    def visit(self, node):

        ref = self.visit(node.ref, False)
        start = self.visit(node.start)
        end = self.visit(node.end)
        self.symbol_table.put(ref, start)
        instructions = node.instructions

        for i in range(start, end):
            
            temp = self.visit(instructions)
            if isinstance(temp, tuple):
                flag, _ = temp
                if flag == 1:
                    return flag
                elif flag == 2:
                    break
                elif flag == 3:
                    continue

            instructions = node.instructions
            self.symbol_table.put(ref, i+1)

        return (0, 0)

    @when(AST.WhileLoop)
    def visit(self, node):

        condition = node.condition
        instructions = node.instructions

        while self.visit(condition):
            flag = self.visit(instructions)
            if flag == 1 or flag == 2:
                return flag
            condition = node.condition
            instructions = node.instructions

        return (0, 0)

    @when(AST.IfElseExpr)
    def visit(self, node):

        condition = node.condition
        if_instructions = node.if_instructions
        else_instructions = node.else_instructions

        if self.visit(condition):
            temp = self.visit(if_instructions)
            if isinstance(temp, tuple):
                flag, _ = temp
                if flag == 1 or flag == 2 or flag == 3:
                    return temp
        else:
            temp = self.visit(else_instructions)
            if isinstance(temp, tuple):
                flag, _ = temp
                if flag == 1 or flag == 2 or flag == 3:
                    return temp

        return (0, 0)

    @when(AST.Print)
    def visit(self, node):
        value = self.visit(node.value)
        if self.config["pp"]:
            print("Print: ", value)

    @when(AST.ReturnStatement)
    def visit(self, node):
        return (1, self.visit(node.value))

    @when(AST.BreakStatement)
    def visit(self, node):
        return (2, self.visit(node.value))

    @when(AST.ContinueStatement)
    def visit(self, node):
        return (3, self.visit(node.value))

    # ==================================================================================================================
    # EXPRESSIONS
    # ==================================================================================================================

    @when(AST.BinExpr)
    def visit(self, node):
        
        if node.left == "(":
            return self.visit(node.op)

        left = self.visit(node.left)
        op = node.op
        right = self.visit(node.right)

        return self.ops[op](left, right)

    @when(AST.RelExpr)
    def visit(self, node):

        left = self.visit(node.left)
        op = node.op
        right = self.visit(node.right)

        return self.ops[op](left, right)

    # ==================================================================================================================
    # REFERANCE
    # ==================================================================================================================

    @when(AST.IDRef)
    def visit(self, node, getValue = True):

        name = node.name

        if getValue:
            return self.symbol_table.get(name)
        else:
            return name


    # ==================================================================================================================
    # VALUES
    # ==================================================================================================================

    @when(AST.Expr)
    def visit(self, node):
        expr = self.visit(node.expr)
        return expr

    @when(AST.StringOfValues)
    def visit(self, node):
        if len(node.values) == 1:
            return self.visit(node.values[0])
        return [self.visit(val) for val in node.values]

    @when(AST.Value)
    def visit(self, node):
        value = self.visit(node.value)
        return value

    @when(AST.IntNum)
    def visit(self, node):
        return node.value

    @when(AST.FloatNum)
    def visit(self, node):
        return node.value

    @when(AST.String)
    def visit(self, node):
        return node.value

    @when(AST.EyeFunc)
    def visit(self, node):

        size = self.visit(node.size)

        return np.eye(size)

    @when(AST.OnesFunc)
    def visit(self, node):

        size = self.visit(node.size)

        return np.ones((size, size))

    @when(AST.ZerosFunc)
    def visit(self, node):

        size = self.visit(node.size)

        return np.zeros((size, size))

    @when(AST.NegationRef)
    def visit(self, node):

        value = self.visit(node.value)

        return (-1) * value
