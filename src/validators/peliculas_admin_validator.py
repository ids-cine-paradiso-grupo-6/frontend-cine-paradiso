def validar_pelicula_form(form):
    errores = {}
    
    if not form.get("titulo") or not form.get("titulo").strip():
        errores["titulo"] = "El título de la película es obligatorio."
        
    duracion = form.get("duracion")
    if not duracion:
        errores["duracion"] = "La duración es obligatoria."
    else:
        try:
            if int(duracion) <= 0:
                errores["duracion"] = "La duración debe ser mayor a 0 minutos."
        except ValueError:
            errores["duracion"] = "La duración debe ser un número válido."
            
    return errores