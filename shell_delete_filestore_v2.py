import os

BLOQUE = 1000

# SQL directo: incluye adjuntos de campos binarios (el _search del ORM los oculta) y no llena la caché.
# db_datas IS NULL: no tocar adjuntos guardados en la BD (ir_attachment.location = db)
env.cr.execute("SELECT id, store_fname FROM ir_attachment "
               "WHERE type = 'binary' AND db_datas IS NULL ORDER BY id")
Attachment = env['ir.attachment'].sudo()
ids = [aid for aid, fname in env.cr.fetchall()
       if not fname or not os.path.exists(Attachment._full_path(fname))]
print('Adjuntos a borrar: %s' % len(ids))

fallidos = []
total = (len(ids) + BLOQUE - 1) // BLOQUE
for n, i in enumerate(range(0, len(ids), BLOQUE), 1):
    lote = ids[i:i + BLOQUE]
    try:
        Attachment.browse(lote).unlink()
        env.cr.commit()
    except Exception:
        env.cr.rollback()
        for aid in lote:  # reintento uno por uno para no perder el lote entero
            try:
                Attachment.browse(aid).unlink()
                env.cr.commit()
            except Exception as e:
                env.cr.rollback()
                fallidos.append((aid, str(e)))
    print('%s / %s | %s...%s' % (str(n).zfill(len(str(total))), total, lote[0], lote[-1]))
print('Fallidos (%s): %s' % (len(fallidos), fallidos[:50]))
