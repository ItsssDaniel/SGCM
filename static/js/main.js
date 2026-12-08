// static/js/main.js

function limpiarFormulario() {
    document.getElementById('formContacto').reset();
}

function mostrarAlerta(mensaje) {
    const alerta = document.createElement('div');
    alerta.className = 'custom-alert';
    alerta.innerHTML = `<span>${mensaje}</span>`;
    
    document.body.appendChild(alerta);
    
    // Auto-remover después de 4 segundos
    setTimeout(() => {
        alerta.style.opacity = '0';
        setTimeout(() => alerta.remove(), 300);
    }, 4000);
}

// --- FUNCIONES PARA MODALES DE USUARIOS ---

// NUEVA FUNCIÓN: Llenar la lista de especialidades/áreas según el rol
function actualizarOpcionesEspecialidad(tipoUsuario, idSelect) {
    const select = document.getElementById(idSelect);
    if (!select) return; // Evita errores si el campo no existe
    
    select.innerHTML = ''; // Limpiamos las opciones actuales

    const opciones = {
        'paciente': ['N/A'],
        'administrador': ['N/A'],
        'medico': ['Medicina General', 'Alergología', 'Cardiología', 'Dermatología', 'Ginecología', 'Neurología', 'Odontología', 'Pediatría', 'Urología'],
        'recepcionista': ['Atención a Clientes', 'Caja y Cobro', 'Admisión de Urgencias', 'Archivo Clínico'],
        'personal_extra': ['Mantenimiento General', 'Limpieza', 'Seguridad', 'Soporte de Sistemas']
    };

    // Si el rol existe en nuestra lista, creamos las opciones
    if (opciones[tipoUsuario]) {
        opciones[tipoUsuario].forEach(opc => {
            let option = document.createElement('option');
            option.value = opc;
            option.text = opc;
            select.appendChild(option);
        });
    }
}

// Modal Crear Usuario
function abrirModalUsuario() {
    document.getElementById('modalUsuario').style.display = 'flex';
    toggleCamposExtra();
}

function cerrarModalUsuario() {
    document.getElementById('modalUsuario').style.display = 'none';
}

function toggleCamposExtra() {
    const tipo = document.getElementById('selectTipoUsuario').value;
    const camposMedico = document.getElementById('camposMedico');
    const camposEmpleado = document.getElementById('camposEmpleado');
    const camposPaciente = document.getElementById('camposPaciente');

    // Actualizamos la lista dinámica
    actualizarOpcionesEspecialidad(tipo, 'selectEspecialidad');

    if (tipo === 'medico') {
        if(camposMedico) camposMedico.style.display = 'block';
        if(camposEmpleado) camposEmpleado.style.display = 'block';
        if(camposPaciente) camposPaciente.style.display = 'none';
    // AQUÍ ESTÁ LA CORRECCIÓN: Agregamos al administrador
    } else if (tipo === 'recepcionista' || tipo === 'personal_extra' || tipo === 'administrador') {
        if(camposMedico) camposMedico.style.display = 'none';
        if(camposEmpleado) camposEmpleado.style.display = 'block';
        if(camposPaciente) camposPaciente.style.display = 'none';
    } else { // Si es paciente
        if(camposMedico) camposMedico.style.display = 'none';
        if(camposEmpleado) camposEmpleado.style.display = 'none';
        if(camposPaciente) camposPaciente.style.display = 'block';
    }
}

// Modal Editar Usuario
function abrirModalEditar(btn) {
    const data = btn.dataset;
    
    // 1. Asignamos el tipo y generamos la lista
    document.getElementById('editTipoUsuario').value = data.tipo;
    toggleCamposExtraEdit(); 
    
    // 2. Truco inteligente para Especialidades antiguas
    let selectEsp = document.getElementById('editEspecialidad');
    let especialidadBD = data.especialidad !== "None" && data.especialidad !== "" ? data.especialidad : "N/A";
    
    // Si la especialidad no existe en la nueva lista, la agregamos temporalmente para no perderla
    let existe = Array.from(selectEsp.options).some(opt => opt.value === especialidadBD);
    if (!existe) {
        let nuevaOpcion = document.createElement('option');
        nuevaOpcion.value = especialidadBD;
        nuevaOpcion.text = especialidadBD;
        selectEsp.appendChild(nuevaOpcion);
    }
    
    // 3. Llenamos todos los campos
    document.getElementById('editNombres').value = data.nombres;
    document.getElementById('editApellidos').value = data.apellidos;
    document.getElementById('editEmail').value = data.email;
    // --- LÓGICA DE TELÉFONO SEPARADO ---
    let telCompleto = data.telefono !== "None" ? data.telefono : "";
    if (telCompleto.includes(" ")) {
        let partes = telCompleto.split(" ");
        let prefijo = partes[0]; 
        let numero = partes[1];  
        
        let selectPrefijo = document.getElementById('prefijo_editar');
        let existe = Array.from(selectPrefijo.options).some(opt => opt.value === prefijo);
        if (!existe && prefijo !== "") {
            let nuevaOpt = document.createElement('option');
            nuevaOpt.value = prefijo;
            nuevaOpt.text = "🌍 " + prefijo;
            selectPrefijo.appendChild(nuevaOpt);
        }
        selectPrefijo.value = prefijo;
        document.getElementById('tel_input_editar').value = numero;
    } else {
        document.getElementById('prefijo_editar').value = "+52";
        document.getElementById('tel_input_editar').value = telCompleto;
    }
    // ------------------------------------
    document.getElementById('editEspecialidad').value = especialidadBD; // Usamos la variable segura
    document.getElementById('editCedula').value = data.cedula !== "None" ? data.cedula : "";
    document.getElementById('editSalario').value = data.salario !== "None" ? data.salario : "";
    document.getElementById('editTurno').value = data.turno !== "None" ? data.turno : "";
    
    document.getElementById('editFechaNacimiento').value = data.fechanac !== "None" ? data.fechanac : "";
    document.getElementById('editTipoSangre').value = data.sangre !== "None" ? data.sangre : "";
    document.getElementById('editPeso').value = data.peso !== "None" ? data.peso : "";
    document.getElementById('editAltura').value = data.altura !== "None" ? data.altura : "";
    document.getElementById('editAlergias').value = data.alergias !== "None" ? data.alergias : "";
    
    document.getElementById('formEditarUsuario').action = `/dashboard/usuarios/editar/${data.id}/`;
    document.getElementById('modalEditarUsuario').style.display = 'flex';
}

function toggleCamposExtraEdit() {
    const tipo = document.getElementById('editTipoUsuario').value;
    const camposMedico = document.getElementById('editCamposMedico');
    const camposEmpleado = document.getElementById('editCamposEmpleado');
    const camposPaciente = document.getElementById('editCamposPaciente'); 

    // Actualizamos la lista dinámica en edición
    actualizarOpcionesEspecialidad(tipo, 'editEspecialidad');

    if (tipo === 'medico') {
        if(camposMedico) camposMedico.style.display = 'block';
        if(camposEmpleado) camposEmpleado.style.display = 'block';
        if(camposPaciente) camposPaciente.style.display = 'none';
    // AQUÍ ESTÁ LA CORRECCIÓN: Agregamos al administrador
    } else if (tipo === 'recepcionista' || tipo === 'personal_extra' || tipo === 'administrador') {
        if(camposMedico) camposMedico.style.display = 'none';
        if(camposEmpleado) camposEmpleado.style.display = 'block';
        if(camposPaciente) camposPaciente.style.display = 'none';
    } else { // Paciente
        if(camposMedico) camposMedico.style.display = 'none';
        if(camposEmpleado) camposEmpleado.style.display = 'none';
        if(camposPaciente) camposPaciente.style.display = 'block';
    }
}

function cerrarModalEditar() {
    document.getElementById('modalEditarUsuario').style.display = 'none';
}

// --- FUNCIONES PARA MODALES DE CITAS ---
function abrirModalCita() {
    document.getElementById('modalCita').style.display = 'flex';
}

function cerrarModalCita() {
    document.getElementById('modalCita').style.display = 'none';
}

// Modal Editar Cita
function abrirModalEditarCita(btn) {
    const data = btn.dataset;
    
    // Rellenamos los campos del formulario con los datos extraídos
    document.getElementById('editCitaPaciente').value = data.paciente;
    document.getElementById('editCitaMedico').value = data.medico;
    document.getElementById('editCitaFecha').value = data.fecha;
    document.getElementById('editCitaHora').value = data.hora;
    document.getElementById('editCitaMotivo').value = data.motivo;
    document.getElementById('editCitaEstado').value = data.estado;
    
    // Asignamos la ruta correcta con el ID de la cita para que el backend sepa cuál actualizar
    document.getElementById('formEditarCita').action = `/dashboard/citas/editar/${data.id}/`;
    
    document.getElementById('modalEditarCita').style.display = 'flex';
}

function cerrarModalEditarCita() {
    document.getElementById('modalEditarCita').style.display = 'none';
}


// ==========================================
// UNIR EL PREFIJO Y EL NÚMERO ANTES DE ENVIAR
// ==========================================
document.addEventListener('submit', function(e) {
    // Si se está enviando el formulario de crear...
    if(e.target && e.target.id === 'formCrearUsuario') {
        let prefijo = document.getElementById('prefijo_crear').value;
        let num = document.getElementById('tel_input_crear').value;
        document.getElementById('hidden_telefono_crear').value = prefijo + " " + num;
    }
    
    // Si se está enviando el formulario de editar...
    if(e.target && e.target.id === 'formEditarUsuario') {
        let prefijo = document.getElementById('prefijo_editar').value;
        let num = document.getElementById('tel_input_editar').value;
        document.getElementById('hidden_telefono_editar').value = prefijo + " " + num;
    }
});

// ==========================================
    // MINI CALENDARIO DE HORARIOS DISPONIBLES
    // ==========================================
    function cargarHorariosDisponibles() {
        const medico = document.getElementById('selectCitaMedico').value;
        const fecha = document.getElementById('selectCitaFecha').value;
        const contenedor = document.getElementById('contenedorHorarios');
        const inputHora = document.getElementById('inputHoraSecreta');

        if (!medico || !fecha) return;

        contenedor.innerHTML = '<p style="grid-column: span 4; text-align: center;">Cargando disponibilidad...</p>';
        inputHora.value = ""; // Limpiamos la hora anterior

        // Consultamos a nuestro backend
        fetch(`/dashboard/citas/api/horarios/?medico=${medico}&fecha=${fecha}`)
        .then(response => response.json())
        .then(data => {
            contenedor.innerHTML = '';
            const ocupadas = data.ocupadas; // Array que manda Python ["09:00", "14:30"]

            // Generamos turnos de 08:00 a 18:00 cada 30 minutos
            let horaActual = 8;
            let minutoActual = 0;

            for(let i = 0; i < 20; i++) {
                let hStr = horaActual.toString().padStart(2, '0');
                let mStr = minutoActual === 0 ? "00" : "30";
                let horaFormato = `${hStr}:${mStr}`;

                let btn = document.createElement('button');
                btn.type = "button";
                btn.className = "btn-hora";
                btn.textContent = horaFormato;

                // Verificamos si la hora exacta está ocupada
                if (ocupadas.includes(horaFormato) || ocupadas.includes(`${horaFormato}:00`)) {
                    btn.disabled = true;
                    btn.title = "Ocupado";
                } else {
                    // Si está libre, le damos la función de clic
                    btn.onclick = function() {
                        // Quitamos el color al anterior
                        document.querySelectorAll('.btn-hora.seleccionada').forEach(b => b.classList.remove('seleccionada'));
                        // Pintamos este
                        btn.classList.add('seleccionada');
                        // Guardamos el dato secreto para Python
                        inputHora.value = horaFormato;
                    };
                }
                
                contenedor.appendChild(btn);

                // Sumamos 30 minutos al reloj
                if (minutoActual === 0) {
                    minutoActual = 30;
                } else {
                    minutoActual = 0;
                    horaActual++;
                }
            }
        })
        .catch(error => {
            contenedor.innerHTML = '<p style="grid-column: span 4; color: red;">Error al cargar horarios.</p>';
        });
    }