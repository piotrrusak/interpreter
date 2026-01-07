import click

from src.my_scanner import MyScanner
from src.my_parser import MyParser
from src.interpreter import Interpreter

@click.group()
def cli():
    pass

@cli.command()
@click.argument('filepath', type=click.Path(exists=True))
@click.option('-pp', default=True, help="An argument that controls whether the program print shows on command line or not.")
@click.option('-rp', default=True, help="An argument that controls whether the program output shows on command line or not.")
def interpret(filepath, pp, rp):
    interpreter = Interpreter()
    interpreter(filepath, pp=pp, rp=rp)

@cli.command()
@click.argument('filepath', type=click.Path(exists=True))
@click.option('-d', default=True, help="An argument that controls whether the AST shows on command line or not.")
def parse(filepath, d):
    my_parser = MyParser()
    with open(filepath, "r") as f:
        data = f.read()
    my_parser(data, d=d)

@cli.command()
@click.argument('filepath', type=click.Path(exists=True))
@click.option('-d', default=True, help="An argument that controls whether the tokens shows on command line or not.")
def lex(filepath, d):
    my_scanner = MyScanner()
    with open(filepath, "r") as f:
        data = f.read()
    my_scanner(data, d=d)