import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import '../../../constants/constants.dart' as cst;
import '../../../api/hivebox/hive_box_api.dart' as hb;

class ModificarTareaNormal extends StatefulWidget {
  final Map<String, dynamic> task;

  ModificarTareaNormal({required this.task});

  @override
  _ModificarTareaNormalState createState() => _ModificarTareaNormalState();
}

class _ModificarTareaNormalState extends State<ModificarTareaNormal> {
  final _descripcionController = TextEditingController();
  final _nombreController = TextEditingController();
  String _periodicidad = "0";
  String _puntos = "0";
  String? _objetivoSeleccionado;
  List<Map<String, dynamic>> _objetivos = [];
  bool _isLoading = true;

  final Map<String, String> periodicidadMap = {
    "0": "Diaria",
    "1": "Semanal",
    "2": "Mensual",
    "3": "Anual",
  };

  @override
  void initState() {
    super.initState();
    _descripcionController.text = widget.task['cuerpo'] ?? '';
    _nombreController.text = widget.task['cabecera'] ?? '';
    _periodicidad = widget.task['periodicidad']?.toString() ?? "0";
    _puntos = widget.task['puntos']?.toString() ?? "0";
    _objetivoSeleccionado = widget.task['objective']?['id']?.toString() ?? "Sin objetivo asignado";
    _fetchObjetivos();
  }

  Future<void> _fetchObjetivos() async {
    try {
      final response = await http.get(
        Uri.parse(cst.uriObjectivesList),
        headers: {
          'Content-Type': 'application/json',
          cst.authHeader: '${cst.authTokenType} ${await _getToken()}',
        },
      );

      if (response.statusCode == 200) {
        final List<dynamic> data = jsonDecode(response.body);
        setState(() {
          _objetivos = data.map((e) => {'id': e['id'], 'nombre': e['nombre']}).toList();

          final objetivoInicial = widget.task['objective']?['id'];
          if (objetivoInicial != null &&
              _objetivos.any((objetivo) => objetivo['id'] == objetivoInicial)) {
            _objetivoSeleccionado = objetivoInicial.toString();
          } else {
            _objetivoSeleccionado = "Sin objetivo asignado";
          }
          _isLoading = false;
        });
      } else {
        _mostrarError('Error al obtener los objetivos: ${response.body}');
      }
    } catch (e) {
      _mostrarError('Error de red: $e');
    }
  }

  Future<void> _modifyTask(int taskId) async {
    final uri = '${cst.uriModifyNormalTask}$taskId/';
    final updatedTask = {
      'cabecera': _nombreController.text,
      'cuerpo': _descripcionController.text,
      'periodicidad': int.parse(_periodicidad),
      'puntos': _puntos,
      'objective': _objetivoSeleccionado == "Sin objetivo asignado" ? null : _objetivoSeleccionado,
    };

    try {
      final response = await http.put(
        Uri.parse(uri),
        headers: {
          'Content-Type': 'application/json',
          cst.authHeader: '${cst.authTokenType} ${await _getToken()}',
        },
        body: jsonEncode(updatedTask),
      );

      if (response.statusCode == 200) {
        _mostrarExito(_nombreController.text);
      } else {
        _mostrarError('Error al modificar la tarea: ${response.body}');
      }
    } catch (e) {
      _mostrarError('Error de red: $e');
    }
  }

  Future<String> _getToken() async {
    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }
    return token;
  }

  void _mostrarConfirmacion(String nombreTarea, int taskId) {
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
            '¿Está seguro de que quiere modificar la tarea $nombreTarea?',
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
                    _modifyTask(taskId);
                  },
                  child: Text('Modificar'),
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
  }

  void _mostrarExito(String nombreTarea) {
    showDialog(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          title: Text(
            'Éxito',
            textAlign: TextAlign.center,
            style: TextStyle(
              fontFamily: 'Poppins',
              fontWeight: FontWeight.bold,
              fontSize: 18,
              color: Color(0xff2d3f69),
            ),
          ),
          content: Text(
            'La tarea $nombreTarea se ha modificado correctamente.',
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

  void _mostrarError(String mensaje) {
    showDialog(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          title: Text(
            'Error',
            style: TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.bold,
              fontFamily: 'Poppins',
              color: Colors.red,
            ),
          ),
          content: Text(mensaje),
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

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Modificar Tarea asociada a un Objetivo',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontWeight: FontWeight.bold,
            fontSize: 16,
            color: Colors.white,
          ),
        ),
        centerTitle: true,
        backgroundColor: const Color(0xff2d3f69),
        iconTheme: IconThemeData(
          color: Colors.white,
        ),
      ),
      body: _isLoading
          ? Center(child: CircularProgressIndicator())
          : Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            _buildTextField("Nombre", _nombreController, true),
            SizedBox(height: 10),
            _buildTextField("Descripción", _descripcionController, true),
            SizedBox(height: 10),
            _buildDropdownField(
              "Periodicidad",
              _periodicidad,
              periodicidadMap,
                  (String? newValue) {
                setState(() {
                  _periodicidad = newValue!;
                });
              },
            ),
            SizedBox(height: 10),
            _buildDropdownField(
              "Puntos",
              _puntos,
              {
                "0": "0",
                "1": "1",
                "5": "5",
                "10": "10",
                "25": "25",
                "50": "50",
              },
                  (String? newValue) {
                setState(() {
                  _puntos = newValue!;
                });
              },
            ),
            SizedBox(height: 10),
            _buildDropdownFieldObjetivo(),
            SizedBox(height: 20),
            ElevatedButton(
              onPressed: () => _mostrarConfirmacion(_nombreController.text, widget.task['id']),
              style: ElevatedButton.styleFrom(
                backgroundColor: Color(0xff2d3f69),
                foregroundColor: Colors.white,
              ),
              child: Text('Modificar Tarea asociada a un Objetivo'),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildTextField(String label, TextEditingController controller, bool isRequired) {
    return TextFormField(
      controller: controller,
      style: TextStyle(
        fontFamily: 'Poppins',
        fontSize: 16,
        fontWeight: FontWeight.w300,
        color: Colors.black,
      ),
      decoration: InputDecoration(
        labelText: label,
        labelStyle: TextStyle(
          fontFamily: 'Poppins',
          color: Color(0xff2d3f69),
          fontSize: 22,
          fontWeight: FontWeight.w400,
        ),
      ),
      validator: (value) {
        if (isRequired && (value == null || value.isEmpty)) {
          return 'Por favor, ingrese ${label.toLowerCase()}';
        }
        return null;
      },
    );
  }

  Widget _buildDropdownField(String label, String value, Map<String, String> items, void Function(String?)? onChanged) {
    return DropdownButtonFormField<String>(
      value: value,
      decoration: InputDecoration(
        labelText: label,
        labelStyle: TextStyle(
          fontFamily: 'Poppins',
          color: Color(0xff2d3f69),
          fontSize: 22,
          fontWeight: FontWeight.w400,
        ),
      ),
      onChanged: onChanged,
      items: items.entries.map((entry) {
        return DropdownMenuItem(
          child: Text(
            entry.value,
            style: TextStyle(
              fontFamily: 'Poppins',
              fontSize: 16,
              fontWeight: FontWeight.w300,
              color: Colors.black,
            ),
          ),
          value: entry.key,
        );
      }).toList(),
    );
  }

  Widget _buildDropdownFieldObjetivo() {
    return DropdownButtonFormField<String>(
      value: _objetivoSeleccionado,
      decoration: InputDecoration(
        labelText: "Objetivo",
        labelStyle: TextStyle(
          fontFamily: 'Poppins',
          color: Color(0xff2d3f69),
          fontSize: 22,
          fontWeight: FontWeight.w400,
        ),
      ),
      onChanged: (String? newValue) {
        setState(() {
          _objetivoSeleccionado = newValue!;
        });
      },
      items: [
        DropdownMenuItem(
          child: Text(
            "Sin objetivo asignado",
            style: TextStyle(
              fontFamily: 'Poppins',
              fontSize: 16,
              fontWeight: FontWeight.w300,
              color: Colors.black,
            ),
          ),
          value: "Sin objetivo asignado",
        ),
        ..._objetivos.map((objetivo) {
          return DropdownMenuItem(
            child: Text(
              objetivo['nombre'] ?? 'Objetivo sin nombre',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w300,
                color: Colors.black,
              ),
            ),
            value: objetivo['id'].toString(),
          );
        }).toList(),
      ],
    );
  }
}