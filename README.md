# OpenAgents — Web Control Panel para Agentes OpenClaw

OpenAgents es una **plataforma web completa de administración, instalación y orquestación de agentes basados en OpenClaw**, diseñada para adaptarse automáticamente a diversos entornos de ejecución:

| Modo | Descripción |
|------|-------------|
| **local** | Instalación y gestión en Mac Mini u otra máquina local |
| **vps** | VPS económico con recursos limitados |
| **enterprise** | SaaS multi-usuario y escalable en producción |

OpenAgents provee una UI web y APIs para administrar OpenClaw, gestionar agentes, monitorear ejecución, manejar backups y optimizar configuraciones de forma segura y automatizada.

---

## 🧩 ✔️ Características principales

- Detección automática de sistema operativo
- Instalación y configuración de OpenClaw
- UI web responsiva para la gestión de agentes
- Logs en tiempo real y métricas
- Roles de acceso y seguridad (enterprise)
- Backup y restauración de configuración
- Reparación y actualización automática de instalaciones

---

## 🛠 Modos de Ejecución

El modo de ejecución se establece mediante la variable de entorno:

```bash
MODE=local
MODE=vps
MODE=enterprise
