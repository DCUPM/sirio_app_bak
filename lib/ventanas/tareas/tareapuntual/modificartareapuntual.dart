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
      Navigator.of(context).pop(true); // Devuelve true al cerrar la pantalla
    } else {
      throw Exception('Error: Failed to modify task. Status code: ${response.statusCode}');
    }
  }

  Future<void> _fetchUpdatedData() async {
    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }

    final url = Uri.parse(cst.uriTasksList); // Cambia esto por la URI correcta
    final response = await http.get(
      url,
      headers: {
        cst.authHeader: '${cst.authTokenType} $token',
      },
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      setState(() {
        // Actualiza los datos en la pantalla
        // Por ejemplo, si tienes una lista de tareas:
        // tasks = data['tasks'];
      });
    } else {
      throw Exception('Error: Failed to fetch updated data. Status code: ${response.statusCode}');
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Modificar tarea puntual',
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
                onPressed: () => _modifyTask(widget.task['id']),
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