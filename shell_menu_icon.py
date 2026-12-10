""" Comando para ejecutar desde la terminal del servidor:
OdooSH:
curl -s https://raw.githubusercontent.com/GrupoQuanam/utils/refs/heads/main/shell_menu_icon.py | odoo-bin shell
Servidores configurados quanam:
curl -s https://raw.githubusercontent.com/GrupoQuanam/utils/refs/heads/main/shell_menu_icon.py | odoo-shell
Otros servidores:
curl -s https://raw.githubusercontent.com/GrupoQuanam/utils/refs/heads/main/shell_menu_icon.py | python3 odoo-bin shell -c odoo.conf --no-http
"""
# Script para regenerar los iconos de los menus cuando restauras sin filestore
# full_list: en Odoo <= 18 el search de ir.ui.menu oculta los menus que el usuario del shell
# no ve (p.ej. Link Tracker, del grupo "Funciones tecnicas"); active_test=False incluye archivados
menus = env['ir.ui.menu'].with_context(active_test=False, **{'ir.ui.menu.full_list': True}).search(
    [('web_icon', '!=', False)])
for menu in menus:
    try:
        # write de web_icon recalcula web_icon_data leyendo el archivo del modulo
        menu.write({'web_icon_data': False})
        menu.write({'web_icon': menu.web_icon})
        env.cr.commit()
        if len(menu.web_icon.split(',')) == 2 and not menu.web_icon_data:
            print('Sin archivo de icono: %s (%s)' % (menu.complete_name, menu.web_icon))
    except Exception as e:
        env.cr.rollback()
        print('Error en menu %s (%s): %s' % (menu.id, menu.web_icon, e))
# load_menus guarda web_icon_data en el ormcache de cada worker: avisar a los workers
# ya levantados para que lo descarten (Odoo <= 18; en 19+ se avisa solo al hacer commit)
if hasattr(env.registry, 'signal_changes'):
    env.registry.signal_changes()
