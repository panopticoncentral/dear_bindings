from src import code_dom
from src import utils

def mark_internal(dom_element):
    dom_element.is_internal = True
    # For debugging:
    # utils.append_comment_text(dom_element, f" [MARKED-INTERNAL]")

# This modifier looks for anything preceded with a comment that starts with "[Internal]", and marks all of the
# fields/methods from that point until the next blank line as internal
def apply(dom_root):
    for comment in dom_root.list_all_children_of_type(code_dom.DOMComment):
        if not "[Internal" in comment.comment_text:
            continue

        # Attached comments (i.e. at the end of the line) only modify the line they are on
        if comment.is_attached_comment:
            mark_internal(comment.parent)
            continue

        if comment.is_preceding_comment:
            current = comment.parent
        else:
            current = comment.parent.get_next_child(comment)

        # Skip any blank lines and comments after the comment
        while (current is not None) and (isinstance(current, code_dom.DOMBlankLines) or isinstance(current, code_dom.DOMComment)):
            current = current.parent.get_next_child(current)

        if current is None:
            continue

        # If class/struct/union, only mark the immediate class/struct/union as internal
        if isinstance(current, code_dom.DOMClassStructUnion):
            mark_internal(current)
            continue

        # If field, mark all remaining fields as internal
        if isinstance(current, code_dom.DOMFieldDeclaration):
            while current is not None:
                if isinstance(current, code_dom.DOMFieldDeclaration):
                  mark_internal(current)
                current = current.parent.get_next_child(current)
            continue

        # For everything else, just mark as internal until you get to a blank line or end of scope
        while (current is not None) and (not isinstance(current, code_dom.DOMBlankLines)):
            mark_internal(current)
            current = current.parent.get_next_child(current)
