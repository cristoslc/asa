"""Root CLI entry point for asa."""

import click

from asa.auth import auth
from asa.tasks import task
from asa.sections import sections
from asa.projects import projects
from asa.comments import comment
from asa.attachments import attach
from asa.search import search
from asa.cache import cache


@click.group()
def cli():
    """A CLI for Asana, built for agents and humans."""


cli.add_command(auth)
cli.add_command(task)
cli.add_command(sections)
cli.add_command(projects)
cli.add_command(comment)
cli.add_command(attach)
cli.add_command(search)
cli.add_command(cache)
