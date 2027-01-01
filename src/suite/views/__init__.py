"""What each page says, as typed records with no HTML in them.

A view is worked out from the records each time it is asked for. It reads and never acts: nothing here can
post, ask a model, start an agent or run a check. How a view looks is the web face's business
(`suite.web`), which turns each record into a page and adds nothing of its own to what the page says.
"""
