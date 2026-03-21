// lib/creartareapuntual.dart
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import '../../../constants/constants.dart' as cst;
import '../../../api/hivebox/hive_box_api.dart' as hb;
import 'package:intl/intl.dart';

class CrearTareaPuntual extends StatefulWidget {
  @override
  _CrearTareaPuntualState createState() => _CrearTareaPuntualState();
}

class _CrearTareaPuntualState extends State<CrearTareaPuntual> {
  final _formKey = GlobalKey<FormState>();
  final TextEditingController _tituloController = TextEditingController();
  final TextEditingController _descripcionController = TextEditingController();
  final TextEditingController _ubicacionController = TextEditingController();
  final TextEditingController _fechaInicioController = TextEditingController();
  final TextEditingController _fechaFinController = TextEditingController();
  String _alumnoAsignado = "Sin alumno asignado";
  String _puntos = "1";
  List<Map<String, dynamic>> _alumnos = [{"id": null, "name": "Sin alumno asignado"}];

  @override
  void initState() {
    super.initState();
    _fetchAlumnos();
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

  Future<void> _fetchAlumnos() async {
    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }
    final url = Uri.parse(cst.uriListUsers);
    final response = await http.get(
      url,
      headers: {cst.authHeader: '${cst.authTokenType} $token'},
    );
    if (response.statusCode == 200) {
      final dynamic data = jsonDecode(response.body);
      if (data is List) {
        setState(() {
          _alumnos = <Map<String, dynamic>>[
            {"id": null, "name": "Sin alumno asignado"}
          ] +
              data.map<Map<String, dynamic>>((alumno) => {
                    "id": alumno['pk'].toString(),
                    // Mostrar nombre y apellidos del alumno (sin pk)
                    "name": ('${alumno['profile']['nombre'] ?? ''} ${alumno['profile']['apellidos'] ?? ''}').trim()
                  }).toList();
        });
      } else {
        throw Exception('Error: Unexpected response format.');
      }
    } else {
      throw Exception(
          'Error: Failed to fetch alumnos. Status code: ${response.statusCode}');
    }
  }

  Future<void> _createTask() async {
    if (!_formKey.currentState!.validate()) {
      return;
    }

    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }

    final url = Uri.parse(cst.uriCreationPuntualTask);
    final response = await http.post(
      url,
      headers: {
        cst.authHeader: '${cst.authTokenType} $token',
        'Content-Type': 'application/json',
      },
      body: jsonEncode({
        "cabecera": _tituloController.text,
        "cuerpo": _descripcionController.text,
        "ubicacion": _ubicacionController.text,
        "fecha_inicio": _fechaInicioController.text,
        "fecha_fin": _fechaFinController.text,
        "puntos": int.parse(_puntos),
        "estado": 1,
      }),
    );

    if (response.statusCode == 201) {
      final taskData = jsonDecode(response.body);
      if (_alumnoAsignado != "Sin alumno asignado") {
        final selectedAlumno = _alumnos.firstWhere((alumno) => alumno['name'] == _alumnoAsignado);
        await _assignTaskToUser(int.parse(selectedAlumno['id']), taskData['id']);
      }
      showDialog(
        context: context,
        builder: (BuildContext context) {
          return AlertDialog(
            title: Text(
              'Éxito',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 20,
                fontWeight: FontWeight.bold,
                color: Color(0xff2d3f69),
              ),
            ),
            content: Text(
              'La tarea puntual se ha creado correctamente.',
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
                  Navigator.of(context).pop(); // Regresa a la pantalla anterior
                },
                child: Text(
                  'Aceptar',
                  style: TextStyle(
                    fontFamily: 'Poppins',
                    color: Color(0xff2d3f69),
                  ),
                ),
              ),
            ],
          );
        },
      );
    } else {
      throw Exception('Error: Failed to create task. Status code: ${response.statusCode}');
    }
  }

  Future<void> _assignTaskToUser(int userId, int taskId) async {
    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }

    final url = Uri.parse(cst.uriAssignTaskToUser);
    final response = await http.post(
      url,
      headers: {
        cst.authHeader: '${cst.authTokenType} $token',
        'Content-Type': 'application/json',
      },
      body: jsonEncode({
        "user_id": userId,
        "task_id": taskId,
        "assignment_date": DateFormat('yyyy-MM-dd').format(DateTime.now()),
      }),
    );

    if (response.statusCode != 200) {
      throw Exception('Error: Failed to assign task to user. Status code: ${response.statusCode}');
    }
  }

  Future<void> _selectDate(BuildContext context, TextEditingController controller) async {
    final DateTime? picked = await showDatePicker(
      context: context,
      initialDate: DateTime.now(),
      firstDate: DateTime(2000),
      lastDate: DateTime(2101),
    );
    if (picked != null) {
      setState(() {
        controller.text = DateFormat('yyyy-MM-dd').format(picked);
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Crear Tarea Puntual',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontWeight: FontWeight.bold,
            color: Colors.white,
          ),
        ),
        centerTitle: true,
        backgroundColor: const Color(0xff2d3f69),
        iconTheme: IconThemeData(
          color: Colors.white, // Flecha de retroceso en blanco
        ),
      ),
      body: ListView(
        padding: EdgeInsets.all(16.0),
        children: <Widget>[
          Form(
            key: _formKey,
            child: Column(
              children: [
                _buildTextField("Título  *", _tituloController, true),
                _buildTextField("Descripción  *", _descripcionController, true),
                _buildTextField("Ubicación  *", _ubicacionController, true),
                _buildDateField("Fecha de inicio  *", _fechaInicioController, true),
                _buildDateField("Fecha de fin  *", _fechaFinController, true),
                _buildDropdownField("Alumno asignado  *", _alumnoAsignado, _alumnos.map((alumno) => alumno['name'] as String).toList(), true, (newValue) {
                  setState(() {
                    _alumnoAsignado = newValue!;
                  });
                }),
                _buildDropdownField("Puntos  *", _puntos, ["1", "5", "10", "25", "50"], true, (newValue) {
                  setState(() {
                    _puntos = newValue!;
                  });
                }),
                SizedBox(height: 20),
                Text(
                  "* Los campos marcados con un * son obligatorios",
                  style: TextStyle(color: Color(0xff2d3f69)),
                ),
                SizedBox(height: 30),
                ElevatedButton(
                  onPressed: _createTask,
                  style: ElevatedButton.styleFrom(
                    backgroundColor: const Color(0xff2d3f69),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(17.0),
                    ),
                    minimumSize: Size(double.infinity, 50),
                  ),
                  child: Text(
                    'Crear tarea puntual',
                    style: TextStyle(
                      fontFamily: 'PoppinsLight',
                      color: Colors.white,
                    ),
                  ),
                ),
              ],
            ),
          ),
        ],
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

  Widget _buildDropdownField(String label, String value, List<String> items, bool isRequired, void Function(String?)? onChanged) {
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
      validator: (value) {
        if (isRequired && (value == null || value.isEmpty)) {
          return 'Por favor, seleccione ${label.toLowerCase()}';
        }
        return null;
      },
    );
  }
}