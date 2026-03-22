"""Root CLI entry point for asa."""

import click

from asa.auth import auth
from asa.tasks import task


@click.group()
def cli():
    """A CLI for Asana, built for agents and humans."""


cli.add_command(auth)
cli.add_command(task)
