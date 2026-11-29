"""Qué herramientas, servidores MCP, complementos y habilidades tiene cargadas una sesión.

Cada agente lo da a su manera; aquí se une en un formato común y se describe en
español, para leerlo en el visor de texto. Solo se lee: no se cambia nada.

- Claude Code lo cuenta al empezar cada turno (``system/init``): servidores
  MCP con su estado, complementos, habilidades, subagentes y herramientas.
- Codex lo da a petición: ``mcpServerStatus/list``, ``skills/list`` y
  ``plugin/list`` (de este, solo los complementos instalados y activos).

Sin wx.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.services import servidores_mcp

#: Estados de los servidores MCP, en español (se traducen al mostrarlos).
ESTADOS_MCP = {
	"connected": N_("conectado"),
	"pending": N_("conectándose"),
	"failed": N_("no ha podido arrancar"),
	"needs-auth": N_("necesita que inicies sesión"),
	"disabled": N_("desactivado"),
	"ready": N_("listo"),
	"starting": N_("arrancando"),
	"notLoggedIn": N_("necesita que inicies sesión"),
	"oAuth": N_("con inicio de sesión"),
	"bearerToken": N_("con clave"),
	"unsupported": N_("sin inicio de sesión"),
}
#: Ámbitos de las habilidades de Codex.
AMBITOS_CODEX = {
	"repo": N_("del proyecto"),
	"user": N_("tuya"),
	"system": N_("de Codex"),
	"admin": N_("del administrador"),
}


@dataclass(slots=True)
class Inventario:
	"""Lo que tiene cargado una sesión. Listas de ``(nombre, detalle)``."""

	agente: str
	servidores_mcp: list[tuple[str, str]] = field(default_factory=list)
	complementos: list[tuple[str, str]] = field(default_factory=list)
	habilidades: list[tuple[str, str]] = field(default_factory=list)
	subagentes: list[tuple[str, str]] = field(default_factory=list)
	herramientas: list[str] = field(default_factory=list)
	#: Por qué falta algo (por ejemplo, «aún no ha empezado»).
	nota: str = ""


def _texto(valor: Any) -> str:
	return " ".join(valor.split()) if isinstance(valor, str) else ""


def _estado(valor: Any) -> str:
	texto = _texto(valor)
	return _(ESTADOS_MCP[texto]) if texto in ESTADOS_MCP else texto


def desde_init_claude(datos: dict[str, Any], estado_mcp: list[dict[str, Any]] | None = None) -> Inventario:
	"""El inventario de Claude Code a partir de su ``system/init``.

	:param estado_mcp: las filas de ``mcp_status``, si Claude Code está abierto: son
		de ahora (el ``system/init`` es de cuando empezó el turno) y traen el motivo.
	"""
	inventario = Inventario("Claude Code")
	if estado_mcp is not None:
		inventario.servidores_mcp = [(s.nombre, servidores_mcp.detalle(s)) for s in servidores_mcp.lista_desde_claude(estado_mcp)]
	else:
		for servidor in datos.get("mcp_servers") or []:
			if isinstance(servidor, dict) and servidor.get("name"):
				inventario.servidores_mcp.append((_texto(servidor["name"]), _estado(servidor.get("status"))))
	for complemento in datos.get("plugins") or []:
		if isinstance(complemento, dict) and complemento.get("name"):
			version = _texto(complemento.get("version"))
			inventario.complementos.append((_texto(complemento["name"]), _("versión {version}").format(version=version) if version else ""))
		elif isinstance(complemento, str):
			inventario.complementos.append((_texto(complemento), ""))
	for habilidad in datos.get("skills") or []:
		if isinstance(habilidad, str) and habilidad.strip():
			inventario.habilidades.append((habilidad.strip(), ""))
	for subagente in datos.get("agents") or []:
		if isinstance(subagente, str) and subagente.strip():
			inventario.subagentes.append((subagente.strip(), ""))
	inventario.herramientas = [_texto(h) for h in datos.get("tools") or [] if isinstance(h, str) and h.strip()]
	return inventario


def desde_codex(mcp: Any, habilidades: Any, complementos: Any) -> Inventario:
	"""El inventario de Codex a partir de sus tres respuestas (cualquiera puede faltar: ``None``)."""
	inventario = Inventario("Codex")
	for servidor in (mcp or {}).get("data") or [] if isinstance(mcp, dict) else []:
		if not isinstance(servidor, dict) or not servidor.get("name"):
			continue
		partes = []
		herramientas = servidor.get("tools")
		if isinstance(herramientas, dict) and herramientas:
			partes.append(ngettext("{n} herramienta", "{n} herramientas", len(herramientas)).format(n=len(herramientas)))
		if servidor.get("toolsError"):
			partes.append(_("error: {error}").format(error=_texto(str(servidor["toolsError"]))[:200]))
		autenticacion = _texto(servidor.get("authStatus"))
		if autenticacion and autenticacion != "unsupported":
			partes.append(_estado(autenticacion))
		if servidor.get("pluginId"):
			partes.append(_("del complemento {complemento}").format(complemento=_texto(servidor["pluginId"])))
		inventario.servidores_mcp.append((_texto(servidor["name"]), ", ".join(partes)))
	for grupo in (habilidades or {}).get("data") or [] if isinstance(habilidades, dict) else []:
		for habilidad in grupo.get("skills") or [] if isinstance(grupo, dict) else []:
			if not isinstance(habilidad, dict) or not habilidad.get("name"):
				continue
			if habilidad.get("enabled") is False:
				continue
			clave_ambito = _texto(habilidad.get("scope"))
			ambito = _(AMBITOS_CODEX[clave_ambito]) if clave_ambito in AMBITOS_CODEX else clave_ambito
			inventario.habilidades.append((_texto(habilidad["name"]), ambito))
	if isinstance(complementos, dict):
		for mercado in complementos.get("marketplaces") or []:
			for complemento in mercado.get("plugins") or [] if isinstance(mercado, dict) else []:
				if not isinstance(complemento, dict) or not complemento.get("installed") or not complemento.get("enabled"):
					continue
				interfaz = complemento.get("interface") if isinstance(complemento.get("interface"), dict) else {}
				nombre = _texto(interfaz.get("displayName")) or _texto(complemento.get("name"))
				inventario.complementos.append((nombre, _texto(interfaz.get("shortDescription"))))
	return inventario


def describir(inventario: Inventario, titulo: str = "") -> str:
	"""Texto para el visor, con un apartado por tipo y una línea por elemento."""
	if titulo:
		cabecera = _("Herramientas de {agente} en «{titulo}»").format(agente=inventario.agente, titulo=titulo)
	else:
		cabecera = _("Herramientas de {agente}").format(agente=inventario.agente)
	lineas = [cabecera, ""]
	if inventario.nota:
		lineas += [inventario.nota, ""]

	def apartado(nombre: str, elementos: list[tuple[str, str]], vacio: str) -> None:
		# Traductores: nombre de un apartado y cuántos elementos tiene, «Complementos (3):».
		lineas.append(_("{apartado} ({n}):").format(apartado=nombre, n=len(elementos)))
		if not elementos:
			lineas.append(vacio)
		for elemento, detalle in elementos:
			lineas.append("- %s%s" % (elemento, ": " + detalle if detalle else ""))
		lineas.append("")

	apartado(_("Servidores MCP y conectores"), inventario.servidores_mcp, pgettext("servidores", "Ninguno."))
	apartado(_("Complementos"), inventario.complementos, pgettext("complementos", "Ninguno."))
	apartado(_("Habilidades"), inventario.habilidades, pgettext("habilidades", "Ninguna."))
	if inventario.subagentes:
		apartado(_("Subagentes"), inventario.subagentes, "")
	if inventario.herramientas:
		propias = [h for h in inventario.herramientas if not h.startswith("mcp__")]
		externas = len(inventario.herramientas) - len(propias)
		lineas.append(_("Herramientas ({total}): {propias} propias del agente y {externas} de servidores MCP.").format(
			total=len(inventario.herramientas), propias=len(propias), externas=externas))
		lineas.append(_("Propias: {lista}.").format(lista=", ".join(propias)))
	return "\n".join(lineas).rstrip() + "\n"
