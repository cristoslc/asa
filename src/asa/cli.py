"""Root CLI entry point for asa."""

import click

from asa.auth import auth


@click.group()
def cli():
    """A CLI for Asana, built for agents and humans."""


cli.add_command(auth)
