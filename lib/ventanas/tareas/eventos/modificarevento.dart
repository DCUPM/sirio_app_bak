import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import '../../../constants/constants.dart' as cst;
import '../../../api/hivebox/hive_box_api.dart' as hb;

class ModificarTareaEvento extends StatefulWidget {
  final Map<String, dynamic> task;

  ModificarTareaEvento({required this.task});

  @override
  _ModificarTareaEventoState createState() => _ModificarTareaEventoState();
}

class _ModificarTareaEventoState extends State<ModificarTareaEvento> {
  final _formKey = GlobalKey<FormState>();
  final _tituloController = TextEditingController();
  final _descripcionController = TextEditingController();
  final _ubicacionController = TextEditingController();
  final _fechaInicioController = TextEditingController();
  final _fechaFinController = TextEditingController();
  final _limiteIntegrantesController = TextEditingController();
  String _puntos = "0";
  List<Map<String, dynamic>> _alumnos = [];

  @override
  void initState() {
    super.initState();
    _tituloController.text = widget.task['cabecera'] ?? '';
    _descripcionController.text = widget.task['cuerpo'] ?? '';
    _ubicacionController.text = widget.task['ubicacion'] ?? '';
    _fechaInicioController.text = widget.task['fecha_inicio'] ?? '';
    _fechaFinController.text = widget.task['fecha_fin'] ?? '';
    _limiteIntegrantesController.text = widget.task['limite_integrantes']?.toString() ?? '';
    _puntos = widget.task['puntos']?.toString() ?? "0";
  }

  Future<List<Map<String, dynamic>>> _fetchAlumnos() async {
    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }

    final url = Uri.parse(cst.uriListUsers);
    final response = await http.get(
      url,
      headers: {
        cst.authHeader: '${cst.authTokenType} $token',
      },
    );
    if (response.statusCode == 200) {
      final data = jsonDecode(response.body) as List;
      return data.map((alumno) {
        return {
          'id': alumno['pk'],
          'nombre': alumno['profile']['nombre'] ?? 'Nombre no disponible',
          'apellidos': alumno['profile']['apellidos'] ??
              'Apellidos no disponibles',
          'asignado': false,
          'modificado': false,
        };
      }).toList();
    } else {
      throw Exception('Error: Failed to fetch alumnos. Status code: ${response.statusCode}');
    }
  }

  Future<void> _mostrarUsuariosAsignados() async {
    final alumnos = await _fetchAlumnos();
    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }

    final url = Uri.parse(cst.uriTasksList);
    final response = await http.get(
      url,
      headers: {cst.authHeader: '${cst.authTokenType} $token'},
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      final task = (data['events'] as List)
          .firstWhere((t) => t['id'] == widget.task['id'], orElse: () => null);

      if (task != null && task['users'] != null) {
        final assignedUserIds = (task['users'] as Map).keys.cast<String>().map(int.parse).toSet();

        for (var alumno in alumnos) {
          if (assignedUserIds.contains(alumno['id'])) {
            alumno['asignado'] = true;
          }
        }
      }
    } else {
      throw Exception('Error: Failed to fetch task data. Status code: ${response.statusCode}');
    }

    setState(() {
      _alumnos = alumnos;
    });

    showDialog(
      context: context,
      builder: (BuildContext context) {
        return StatefulBuilder(
          builder: (context, setStateDialog) {
            return AlertDialog(
              title: Text(
                'Usuarios',
                textAlign: TextAlign.center,
                style: TextStyle(
                  fontFamily: 'Poppins',
                  fontSize: 20,
                  fontWeight: FontWeight.bold,
                  color: Color(0xff2d3f69),
                ),
              ),
              content: SingleChildScrollView(
                child: Column(
                  children: _alumnos.map((alumno) {
                    return CheckboxListTile(
                      title: Text(
                        '${alumno['nombre']} ${alumno['apellidos']}',
                        style: TextStyle(
                          fontFamily: 'Poppins',
                          fontSize: 16,
                          fontWeight: FontWeight.w300,
                          color: Colors.black,
                        ),
                      ),
                      value: alumno['asignado'],
                      activeColor: Color(0xff2d3f69),
                      onChanged: (bool? value) {
                        setStateDialog(() {
                          alumno['asignado'] = value!;
                        });
                        setState(() {
                          alumno['modificado'] = !alumno['modificado'];
                        });
                      },
                    );
                  }).toList(),
                ),
              ),
              actions: [
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    TextButton(
                      onPressed: () async {
                        await _asignarAlumnos();
                        Navigator.of(context).pop();
                        _mostrarConfirmacion();
                      },
                      style: ElevatedButton.styleFrom(
                        backgroundColor: const Color(0xff2d3f69),
                        foregroundColor: Colors.white,
                      ),
                      child: Text('Actualizar'),
                    ),
                    TextButton(
                      onPressed: () {
                        Navigator.of(context).pop();
                      },
                      child: Text('Cerrar'),
                    ),
                  ],
                ),
              ],
            );
          },
        );
      },
    );
  }

  void _mostrarConfirmacion() {
    showDialog(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          title: Text(
            'Éxito',
            textAlign: TextAlign.center,
            style: TextStyle(
              fontFamily: 'Poppins',
              fontSize: 20,
              fontWeight: FontWeight.bold,
              color: Color(0xff2d3f69),
            ),
          ),
          content: Text(
            'Usuarios asignados al evento ${widget.task['cabecera']} actualizados.',
            textAlign: TextAlign.center,
            style: TextStyle(
              fontFamily: 'Poppins',
              fontSize: 16,
              fontWeight: FontWeight.w300,
              color: Colors.black,
            ),
          ),
          actions: [
            TextButton(
              onPressed: () {
                Navigator.of(context).pop();
              },
              child: Text('Aceptar'),
            ),
          ],
        );
      },
    );
  }

  Future<void> _asignarAlumnos() async {
    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }

    final urlAsignar = Uri.parse(cst.uriAssignTaskToUser);
    final urlDesasignar = Uri.parse(cst.uriUnassignTaskToUser);
    final alumnosModificados = _alumnos.where((alumno) => alumno['modificado']).toList();
    final alumnosAsignados = alumnosModificados
        .where((alumno) => alumno['asignado'])
        .map((alumno) => alumno['id'])
        .toList();
    final alumnosNoAsignados = alumnosModificados
        .where((alumno) => !alumno['asignado'])
        .map((alumno) => alumno['id'])
        .toList();

    for (var alumno in alumnosAsignados) {
      final response = await http.post(
        urlAsignar,
        headers: {
          cst.authHeader: '${cst.authTokenType} $token',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({
          'task_id': widget.task['id'],
          'user_id': alumno,
        }),
      );
      if (response.statusCode != 200) {
        throw Exception('Error: Failed to assign task to users. Status code: ${response.statusCode}');
      }
    }

    for (var alumno in alumnosNoAsignados) {
      final response = await http.post(
        urlDesasignar,
        headers: {
          cst.authHeader: '${cst.authTokenType} $token',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({
          'task_id': widget.task['id'],
          'user_id': alumno,
        }),
      );
      if (response.statusCode != 200) {
        throw Exception('Error: Failed to unassign task from users. Status code: ${response.statusCode}');
      }
    }
  }

  Future<void> _modifyTask(int taskId) async {
    if (!_formKey.currentState!.validate()) {
      return;
    }

    final confirm = await showDialog<bool>(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          title: Text(
            'Confirmación',
            textAlign: TextAlign.center,
            style: TextStyle(
              fontFamily: 'Poppins',
              fontSize: 20,
              fontWeight: FontWeight.bold,
              color: Color(0xff2d3f69),
            ),
          ),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(
                '¿Está seguro de que quiere modificar el evento ${_tituloController.text}?',
                textAlign: TextAlign.center,
                style: TextStyle(
                  fontFamily: 'Poppins',
                  fontSize: 16,
                  fontWeight: FontWeight.w300,
                  color: Colors.black,
                ),
              ),
              SizedBox(height: 20),
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  ElevatedButton(
                    onPressed: () {
                      Navigator.of(context).pop(true);
                    },
                    style: ElevatedButton.styleFrom(
                      backgroundColor: const Color(0xff2d3f69),
                      foregroundColor: Colors.white,
                    ),
                    child: Text('Aceptar'),
                  ),
                  TextButton(
                    onPressed: () {
                      Navigator.of(context).pop(false);
                    },
                    child: Text('Cancelar'),
                  ),
                ],
              ),
            ],
          ),
        );
      },
    );

    if (confirm != true) {
      return;
    }

    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }

    final url = Uri.parse('${cst.uriModifyEvent}$taskId/');
    final response = await http.put(
      url,
      headers: {
        cst.authHeader: '${cst.authTokenType} $token',
        'Content-Type': 'application/json',
      },
      body: jsonEncode({
        "cabecera": _tituloController.text,
        "cuerpo": _descripcionController.text.isNotEmpty ? _descripcionController.text : null,
        "ubicacion": _ubicacionController.text,
        "fecha_inicio": _fechaInicioController.text,
        "fecha_fin": _fechaFinController.text.isNotEmpty ? _fechaFinController.text : null,
        "limite_integrantes": int.tryParse(_limiteIntegrantesController.text) ?? 0,
        "puntos": _puntos,
        "estado": 1,
      }),
    );

    if (response.statusCode == 200) {
      _showSuccessDialog();
    } else {
      throw Exception('Error: No se pudo modificar el evento. Código: ${response.statusCode}');
    }
  }

  void _showSuccessDialog() {
    showDialog(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          title: Text(
            'Éxito',
            textAlign: TextAlign.center,
            style: TextStyle(
              fontFamily: 'Poppins',
              fontSize: 20,
              fontWeight: FontWeight.bold,
              color: Color(0xff2d3f69),
            ),
          ),
          content: Text(
            'El evento se ha modificado correctamente.',
            textAlign: TextAlign.center,
            style: TextStyle(
              fontFamily: 'Poppins',
              fontSize: 16,
              fontWeight: FontWeight.w300,
              color: Colors.black,
            ),
          ),
          actions: [
            TextButton(
              onPressed: () {
                Navigator.of(context).pop();
                Navigator.of(context).pop(true);
              },
              child: Text('Aceptar'),
            ),
          ],
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Modificar Evento',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontWeight: FontWeight.bold,
            color: Colors.white,
          ),
        ),
        centerTitle: true,
        backgroundColor: const Color(0xff2d3f69),
        leading: IconButton(
          icon: Icon(Icons.arrow_back, color: Colors.white),
          onPressed: () {
            Navigator.of(context).pop(true);
          },
        ),
      ),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Form(
          key: _formKey,
          child: Column(
            children: [
              _buildTextField("Título", _tituloController, true),
              _buildTextField("Descripción", _descripcionController, false),
              _buildTextField("Ubicación", _ubicacionController, true),
              _buildDateField("Fecha de inicio", _fechaInicioController, true),
              _buildDateField("Fecha de fin", _fechaFinController, false),
              _buildTextField("Límite de integrantes", _limiteIntegrantesController, true),
              _buildDropdownField(
                "Puntos",
                _puntos,
                ["0", "1", "5", "10", "25", "50"],
                    (String? newValue) {
                  setState(() {
                    _puntos = newValue!;
                  });
                },
              ),
              SizedBox(height: 20),
              ElevatedButton(
                onPressed: _mostrarUsuariosAsignados,
                style: ElevatedButton.styleFrom(
                  backgroundColor: const Color(0xff2d3f69),
                  foregroundColor: Colors.white,
                ),
                child: Text('Usuarios Asignados'),
              ),
              SizedBox(height: 20),
              ElevatedButton(
                onPressed: () => _modifyTask(widget.task['id']),
                style: ElevatedButton.styleFrom(
                  backgroundColor: Color(0xff2d3f69),
                  foregroundColor: Colors.white,
                ),
                child: Text('Modificar evento'),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildTextField(String label, TextEditingController controller, bool isRequired) {
    return TextFormField(
      controller: controller,
      decoration: InputDecoration(labelText: label),
      validator: (value) {
        if (isRequired && (value == null || value.isEmpty)) {
          return 'Por favor, ingrese ${label.toLowerCase()}';
        }
        return null;
      },
    );
  }

  Widget _buildDateField(String label, TextEditingController controller, bool isRequired) {
    return TextFormField(
      controller: controller,
      decoration: InputDecoration(labelText: label),
      readOnly: true,
      onTap: () => _selectDate(context, controller),
      validator: (value) {
        if (isRequired && (value == null || value.isEmpty)) {
          return 'Por favor, seleccione ${label.toLowerCase()}';
        }
        return null;
      },
    );
  }

  Widget _buildDropdownField(String label, String value, List<String> items, void Function(String?)? onChanged) {
    return DropdownButtonFormField<String>(
      value: value,
      decoration: InputDecoration(labelText: label),
      onChanged: onChanged,
      items: items.map((item) {
        return DropdownMenuItem(
          child: Text(item),
          value: item,
        );
      }).toList(),
    );
  }

  Future<void> _selectDate(BuildContext context, TextEditingController controller) async {
    final DateTime? picked = await showDatePicker(
      context: context,
      initialDate: DateTime.now(),
      firstDate: DateTime(2000),
      lastDate: DateTime(2100),
    );
    if (picked != null) {
      setState(() {
        controller.text = picked.toIso8601String().split('T').first;
      });
    }
  }
}