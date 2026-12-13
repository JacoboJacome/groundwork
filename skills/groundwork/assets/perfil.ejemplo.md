# Perfil para groundwork

La skill lo lee antes de arrancar un proyecto. Va en `~/.claude/groundwork/perfil.md`, fuera de la
carpeta de la skill, para que una actualización no lo borre. Todo es opcional: lo que falte se pregunta.

- **Autor:** Nombre Apellido <!-- documentos, README, package.json y pyproject -->
- **Carpeta de proyectos:** C:\code <!-- el destino por defecto es <carpeta>/<nombre> -->
- **Identificador de apps móviles:** com.tuempresa <!-- flutter create --org -->
- **País y ley de datos:** Colombia, Ley 1581 de 2012
- **Idioma:** es-CO <!-- interfaz, documentos y commits -->
- **Zona horaria:** America/Bogota <!-- Dependabot y fechas en pantalla -->
- **GitHub:** usuario-u-organizacion <!-- dónde se crean los repos -->
- **Coautoría de Claude en commits:** se pregunta en cada proyecto | siempre | nunca

## Proyectos de referencia

<!-- Repos tuyos que ya resuelven algo bien. Si una plantilla no cubre algo, la skill mira aquí antes de
     inventar. -->

- **Web app:** ruta/al/repo · qué ilustra
- **Plataforma con varios productos:** ruta/al/repo · qué ilustra
- **App móvil:** ruta/al/repo · qué ilustra

## Reglas propias

<!-- Lo que siempre aplica para ti y la skill no trae. -->

- Ej.: mi equipo tiene poca RAM: Supabase local con servicios mínimos y detenido al terminar.
- Ej.: los repos de clientes van en la organización de GitHub del cliente, nunca en la mía.
