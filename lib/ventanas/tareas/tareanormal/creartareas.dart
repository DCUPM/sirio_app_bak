import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import '../../../constants/constants.dart' as cst;
import '../../../api/hivebox/hive_box_api.dart' as hb;
import 'package:intl/intl.dart'; // Importa intl para formatear la fecha

class CrearTareas extends StatefulWidget {
  @override
  _CrearTareasState createState() => _CrearTareasState();
}

class _CrearTareasState extends State<CrearTareas> {
  final _formKey = GlobalKey<FormState>();
  String _periodicidad = "Diaria";
  String _objetivo = "Sin objetivo asociado";
  String _puntos = "1"; // Variable para almacenar el valor seleccionado del desplegable
  final TextEditingController _tituloController = TextEditingController();
  final TextEditingController _descripcionController = TextEditingController();
  List<Map<String, dynamic>> _objetivos = [{"id": null, "name": "Sin objetivo asociado"}];

  @override
  void initState() {
    super.initState();
    _fetchObjectives();
  }

  @override
  void dispose() {
    _tituloController.dispose();
    _descripcionController.dispose();
    super.dispose();
  }

  Future<void> _fetchObjectives() async {
    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }
    final url = Uri.parse(cst.uriObjectivesList);
    final response = await http.get(
        url, headers: {cst.authHeader: '${cst.authTokenType} $token'});
    if (response.statusCode == 200) {
      final dynamic data = jsonDecode(response.body);
      if (data is List) {
        setState(() {
          _objetivos = [{"id": null, "name": "Sin objetivo asociado"}] +
              data.map((objective) => {"id": objective['id'].toString(), "name": '${objective['id']} - ${objective['nombre']}'}).toList();
        });
      } else {
        throw Exception('Error: Unexpected response format.');
      }
    } else {
      throw Exception(
          'Error: Failed to fetch objectives. Status code: ${response.statusCode}');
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

    final url = Uri.parse(cst.uriCreationTask);
    final response = await http.post(
      url,
      headers: {
        cst.authHeader: '${cst.authTokenType} $token',
        'Content-Type': 'application/json',
      },
      body: jsonEncode({
        "cabecera": _tituloController.text,
        "cuerpo": _descripcionController.text,
        "fecha": DateFormat('yyyy-MM-dd').format(DateTime.now()), // Incluye la fecha actual en el formato YYYY-MM-DD
        "periodicidad": ["Diaria", "Semanal", "Mensual", "Anual"].indexOf(_periodicidad),
        "estado": 1,
        "puntos": int.parse(_puntos), // Incluye el valor de "Puntos" en la solicitud
      }),
    );

    if (response.statusCode == 201) {
      final taskData = jsonDecode(response.body);
      if (_objetivo != "Sin objetivo asociado") {
        final selectedObjective = _objetivos.firstWhere((obj) => obj['name'] == _objetivo);
        await _associateTaskWithObjective(int.parse(selectedObjective['id']), taskData['id']);
      }

      // Mostrar el popup de éxito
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
              'La tarea asociada a un objetivo se ha creado correctamente.',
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

  Future<void> _associateTaskWithObjective(int objectiveId, int taskId) async {
    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }

    final url = Uri.parse(cst.uriAddTaskToObjective);
    final response = await http.post(
      url,
      headers: {
        cst.authHeader: '${cst.authTokenType} $token',
        'Content-Type': 'application/json',
      },
      body: jsonEncode({
        "objective_id": objectiveId,
        "task_id": taskId,
      }),
    );

    if (response.statusCode != 200) {
      throw Exception('Error: Failed to associate task with objective. Status code: ${response.statusCode}');
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Crear Tarea Asociada a un Objetivo',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontWeight: FontWeight.w600,
            color: Colors.white,
            fontSize: 16, // Ajusta el tamaño del texto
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
                _buildDropdownField("Periodicidad  *", _periodicidad, ["Diaria", "Semanal", "Mensual", "Anual"], true, (newValue) {
                  setState(() {
                    _periodicidad = newValue!;
                  });
                }),
                _buildDropdownField("Objetivo asociado  *", _objetivo, _objetivos.map((obj) => obj['name'] as String).toList(), true, (newValue) {
                  setState(() {
                    _objetivo = newValue!;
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
                    'Crear tarea',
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
      keyboardType: TextInputType.text, // Permite texto con acentos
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