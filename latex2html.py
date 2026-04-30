from lark import Lark, Transformer, Tree
from dataclasses import dataclass
from typing import List, Union, Optional
from datetime import date

grammar = r"""
?start: document

document: preamble BEGIN_DOC body END_DOC

?preamble: (command | TEXT)*

?body: content*

?content: command
        | environment
        | section
        | TEXT

# -------------------------
# STRUCTURAL ENVIRONMENTS
# -------------------------

environment: BEGIN LBRACE NAME RBRACE body END LBRACE NAME RBRACE

BEGIN: "\\begin"
END: "\\end"

# -------------------------
# COMMANDS
# -------------------------

command: CMD optargs? args*

CMD: "\\" /(?!begin|end)[a-zA-Z]+/

optargs: LBRACK content* RBRACK
args: LBRACE content* RBRACE

# -------------------------
# SECTION
# -------------------------

section: "\\section" STAR? args

STAR: "*"

# -------------------------
# TOKENS
# -------------------------

NAME: /[a-zA-Z]+/

LBRACE: "{"
RBRACE: "}"
LBRACK: "["
RBRACK: "]"

# IMPORTANT: text must be last
TEXT: /[^\\\{\}\[\]\n]+/

BEGIN_DOC: "\\begin{document}"
END_DOC: "\\end{document}"

%import common.WS
%ignore WS
"""

@dataclass
class Node:
    pass

@dataclass
class Text(Node):
    value: str

@dataclass
class Section(Node):
    title: str
    starred: bool

@dataclass
class Command(Node):
    name: str
    args: List[Node]

@dataclass
class Environment(Node):
    name: str
    body: List[Node]

@dataclass
class Document:
    preamble: List[Node]
    body: List[Node]



class ASTBuilder(Transformer):

    def get_args(self, items):
        args = [children[1:-1] for item in items if "args" == item.data.value for children in [item.children]]
        flat = [x for sub in args for x in sub]
        return flat

    def TEXT(self, t):
        return Text(str(t))
    
    def section(self, items):
        starred = items[0].type == "STAR"
        title = self.get_args([items[-1]])[0].value
        return Section(str(title), starred)
    
    def command(self, items):
        name = items[0].value if hasattr(items[0], "value") else str(items[0])
        args = self.get_args(items[1:])
        return Command(name, args)
    
    def environment(self, items):
        name = str(items[2].value)
        body = items[4]
        return Environment(name, body)
    
    def document(self, items):
        return Document(items[0], items[2])
    
    # Collapse Nodes:

    def body(self, items):
        return items

    def preamble(self, items):
        return items

# Globals for rendering
global_title = "undefined"
global_date = date.today().strftime("%B %d, %Y")

def render(node, text_in_p=True, preamble=False):
    global global_title
    global global_date

    if isinstance(node, Text):
        if preamble:
            return ""
        if text_in_p:
            return f"<p>{node.value}</p>\n"
        return node.value

    if isinstance(node, Section):
        tag = "h2" if not node.starred else "h3"
        return f"<{tag}>{node.title}</{tag}>\n"

    if isinstance(node, Command):
        name = node.name

        if name == r"\textbf":
            return "<strong>" + "".join(render(a, text_in_p=False) for a in node.args) + "</strong>"

        if name == r"\blueitem":
            return "<li>" + "".join(render(a, text_in_p=False) for a in node.args) + "</li>\n"

        if name == r"\maketitle":
            return f"<h1>{global_title}</h1>\n" + \
                f"<p class=\"subtitle\">Future Team - {global_date}</p>\n"
    
        if name == r"\newcommand":
            if node.args[0].name == r"\runningtitle":
                global_title = node.args[1].value
        if name == r"\renewcommand":
            if node.args[0].name == r"\today":
                global_date = node.args[1].value            

        #return f"skipcommand-{node}"
        return "".join(render(a, text_in_p, preamble) for a in node.args)

    if isinstance(node, Environment):
        if node.name == "blueitemize":
            return "<ul>" + "".join(render(n) for n in node.body) + "</ul>\n"

        return "".join(render(n) for n in node.body)

    if isinstance(node, Document):
        head_html = "".join(render(n, preamble=True) for n in node.preamble)
        body_html = "".join(render(n) for n in node.body)

        return f"""<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>{global_title}</title>
  {head_html}
  <link href="https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="style.css">
</head>
<body>
<div class="container">
{body_html}
</div>
<footer>
    <p>Mostly made with hate. <a href="https://github.com/regio-beo/flightarea" target="_blank"><svg class="github-icon" viewBox="0 0 24 24" fill="currentColor"><path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v 3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"/></svg></a></p>
  </footer>
</body>
</html>"""

    return ""


def pretty(node, indent=0) -> str:
    pad = "  " * indent

    # TEXT
    if node.__class__.__name__ == "Text":
        return f"{pad}Text({node.value!r})\n"

    # COMMAND
    if node.__class__.__name__ == "Command":
        out = f"{pad}Command({node.name})\n"
        for arg in node.args:
            out += pretty(arg, indent + 1)
        return out

    # SECTION
    if node.__class__.__name__ == "Section":
        star = "*" if node.starred else ""
        return f"{pad}Section{star}({node.title!r})\n"

    # ENVIRONMENT
    if node.__class__.__name__ == "Environment":
        out = f"{pad}Environment({node.name})\n"
        for child in node.body:
            out += pretty(child, indent + 1)
        return out

    # DOCUMENT
    if node.__class__.__name__ == "Document":
        out = f"{pad}Document\n"
        for child in node.body:
            out += pretty(child, indent + 1)
        return out

    return f"{pad}Unknown({node})\n"


def run(code):
    parser = Lark(grammar, parser="lalr", transformer=ASTBuilder())    
    ast = parser.parse(code)        
    #return ast
    return render(ast)

        
import argparse
if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("input", help="input .tex file")
    parser.add_argument("output", help="output .html file")

    args = parser.parse_args()

    with open(args.input, "r") as f:
        content = f.read()

    output = run(content)    

    with open(args.output, "w") as w:
        w.write(output)    
