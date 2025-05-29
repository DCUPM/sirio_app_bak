import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'dart:convert';
import 'package:http/http.dart' as http;
import '../../../constants/constants.dart' as cst;
import '../../../api/hivebox/hive_box_api.dart' as hb;

class ModificarTareaPuntual extends StatefulWidget {
  final Map<String, dynamic> task;

  ModificarTareaPuntual({required this.task});

  @override
  _ModificarTareaPuntualState createState() => _ModificarTareaPuntualState();
}

class _ModificarTareaPuntualState extends State<ModificarTareaPuntual> {
  late TextEditingController _tituloController;
  late TextEditingController _descripcionController;
  late TextEditingController _ubicacionController;
  late TextEditingController _fechaInicioController;
  late TextEditingController _fechaFinController;
  String _puntos = "0";
  List<Map<String, dynamic>> _alumnos = [];
  final _formKey = GlobalKey<FormState>();

  @override
  void initState() {
    super.initState();
    _tituloController = TextEditingController(text: widget.task['cabecera']);
    _descripcionController = TextEditingController(text: widget.task['cuerpo']);
    _ubicacionController = TextEditingController(text: widget.task['ubicacion']);
    _fechaInicioController = TextEditingController(text: widget.task['fecha_inicio']);
    _fechaFinController = TextEditingController(text: widget.task['fecha_fin']);
    _puntos = ["0", "1", "5", "10", "25", "50"].contains(widget.task['puntos'].toString())
        ? widget.task['puntos'].toString()
        : "0";
  }

  @override
  void dispose() {
    _tituloController.dispose();
    _descripcionController.dispose();
    _ubicacionController.dispose();
    _fechaInicioController.dispose();
    _fechaFinController.dispose();
    super.dispose();
  }

  Future<void> _selectDate(BuildContext context, TextEditingController controller) async {
    DateTime? pickedDate = await showDatePicker(
      context: context,
      initialDate: DateTime.now(),
      firstDate: DateTime(2000),
      lastDate: DateTime(2100),
    );
    if (pickedDate != null) {
      setState(() {
        controller.text = DateFormat('yyyy-MM-dd').format(pickedDate);
      });
    }
  }

  Future<void> _modifyTask(int taskId) async {
    if (!_formKey.currentState!.validate()) {
      return;
    }

    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }

    final url = Uri.parse('${cst.uriModifyPunctualTask}$taskId/');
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
        "puntos": int.parse(_puntos),
      }),
    );

    if (response.statusCode == 200) {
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
              'La tarea se ha modificado correctamente.',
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
                  Navigator.of(context).pop(); // Cierra el diálogo
                  Navigator.of(context).pop(true); // Devuelve true al cerrar la pantalla
                },
                child: Text('Aceptar'),
              ),
            ],
          );
        },
      );
    } else {
      throw Exception('Error: Failed to modify task. Status code: ${response.statusCode}');
    }
  }

  void _mostrarUsuariosAsignados() async {
    final alumnos = await _fetchAlumnos();

    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }

    final url = Uri.parse(cst.uriTasksList);
    final response = await http.get(
      url,
      headers: {
        cst.authHeader: '${cst.authTokenType} $token',
      },
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      final task = (data['punctual_tasks'] as List)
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
                        alumno['nombre'] + ' ' + alumno['apellidos'],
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
                          var aux = alumno['modificado']? false : true;
                          alumno['asignado'] = value;
                          alumno['modificado'] = aux;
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
                        Navigator.of(context).pop(true);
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
            'Usuarios asignados a la tarea ${widget.task['cabecera']} actualizados.',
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
        throw Exception('Error: Failed to assign task to users. Status code: ${response.statusCode}');
      }
    }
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
          'id': alumno['pk'] ?? 0, // Valor predeterminado para ID
          'nombre': alumno['profile']['nombre'] ?? 'Nombre no disponible',
          'apellidos': alumno['profile']['apellidos'] ?? 'Apellidos no disponibles',// Valor predeterminado para nombre
          'asignado': false, // Inicialmente no asignado
          'modificado': false, // Inicialmente no modificado
        };
      }).toList();
    } else {
      throw Exception('Error: Failed to fetch alumnos. Status code: ${response.statusCode}');
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Modificar Tarea Puntual',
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
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16.0),
        child: Form(
          key: _formKey,
          child: Column(
            children: <Widget>[
              _buildTextField("Título", _tituloController, true),
              _buildTextField("Descripción", _descripcionController, false),
              _buildTextField("Ubicación", _ubicacionController, true),
              _buildDateField("Fecha de inicio", _fechaInicioController, true),
              _buildDateField("Fecha de fin", _fechaFinController, false),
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
                onPressed: () {
                  showDialog(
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
                        content: Text(
                          '¿Está seguro de que quiere modificar la tarea puntual ${_tituloController.text}?',
                          textAlign: TextAlign.center,
                          style: TextStyle(
                            fontFamily: 'Poppins',
                            fontSize: 16,
                            fontWeight: FontWeight.w300,
                            color: Colors.black,
                          ),
                        ),
                        actions: [
                          Row(
                            mainAxisAlignment: MainAxisAlignment.spaceBetween,
                            children: [
                              ElevatedButton(
                                onPressed: () {
                                  Navigator.of(context).pop();
                                  _modifyTask(widget.task['id']);
                                },
                                child: Text('Aceptar'),
                                style: ElevatedButton.styleFrom(
                                  backgroundColor: const Color(0xff2d3f69),
                                  foregroundColor: Colors.white,
                                ),
                              ),
                              TextButton(
                                onPressed: () {
                                  Navigator.of(context).pop();
                                },
                                child: Text('Cancelar'),
                              ),
                            ],
                          ),
                        ],
                      );
                    },
                  );
                },
                style: ElevatedButton.styleFrom(
                  backgroundColor: Color(0xff2d3f69),
                  foregroundColor: Colors.white,
                ),
                child: Text('Modificar tarea puntual'),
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
      decoration: InputDecoration(
        labelText: label,
        labelStyle: TextStyle(fontFamily: 'PoppinsLight'),
      ),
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
      decoration: InputDecoration(
        labelText: label,
        labelStyle: TextStyle(fontFamily: 'PoppinsLight'),
      ),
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
      decoration: InputDecoration(
        labelText: label,
        labelStyle: TextStyle(fontFamily: 'PoppinsLight'),
      ),
      onChanged: onChanged,
      items: items.map((item) {
        return DropdownMenuItem(
          child: Text(item),
          value: item,
        );
      }).toList(),
    );
  }
}