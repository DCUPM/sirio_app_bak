import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import '../../../constants/constants.dart' as cst;
import '../../../api/hivebox/hive_box_api.dart' as hb;

class ModificarObjetivo extends StatefulWidget {
  final Map<String, dynamic> objetivo;

  ModificarObjetivo({required this.objetivo});

  @override
  _ModificarObjetivoState createState() => _ModificarObjetivoState();
}

class _ModificarObjetivoState extends State<ModificarObjetivo> {
  final _nombreController = TextEditingController();
  final _descripcionController = TextEditingController();
  bool _isLoading = true;
  List<Map<String, dynamic>> _alumnos = [];

  @override
  void initState() {
    super.initState();
    _nombreController.text = widget.objetivo['nombre'] ?? '';
    _descripcionController.text = widget.objetivo['descripcion'] ?? '';
    _isLoading = false;
    _fetchAlumnos();
    _fetchTareas();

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
          'id': alumno['pk'] ?? 0,
          'nombre': alumno['profile']['nombre'] ?? 'Nombre no disponible',
          'apellidos': alumno['profile']['apellidos'] ?? 'Apellidos no disponibles',
          'asignado': false,
          'modificado': false,
        };
      }).toList();
    } else {
      throw Exception('Error: Failed to fetch alumnos. Status code: ${response.statusCode}');
    }
  }

  Future<void> _asignarAlumnos() async {
    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }

    final urlAsignar = Uri.parse(cst.uriAssignObjectiveToUser);
    final urlDesasignar = Uri.parse(cst.uriUnassignObjectiveToUser);
    final alumnosModificados = _alumnos.where((alumno) => alumno['modificado']).toList();
    final alumnosAsignados = alumnosModificados
        .where((alumno) => alumno['asignado'])
        .map((alumno) => alumno['id'])
        .toList();
    final alumnosNoAsignados = alumnosModificados
        .where((alumno) => !alumno['asignado'])
        .map((alumno) => alumno['id'])
        .toList();

    try {
      for (var alumno in alumnosAsignados) {
        final response = await http.post(
          urlAsignar,
          headers: {
            cst.authHeader: '${cst.authTokenType} $token',
            'Content-Type': 'application/json',
          },
          body: jsonEncode({
            'objective_id': widget.objetivo['id'],
            'user_id': alumno,
          }),
        );
        if (response.statusCode != 200) {
          final responseBody = jsonDecode(response.body);
          if (responseBody['error'] == "Missing data: Objective ${widget.objetivo['id']} doesn't have a tasks to assign") {
            _mostrarErrorAsignacion();
          }
          throw Exception('Error: Failed to assign objective to users. Status code: ${response.statusCode}');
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
            'objective_id': widget.objetivo['id'],
            'user_id': alumno,
          }),
        );
        if (response.statusCode != 200) {
          throw Exception('Error: Failed to unassign objective from users. Status code: ${response.statusCode}');
        }
      }
    } catch (e) {
      throw Exception('Error: $e');
    }
  }

  void _mostrarErrorAsignacion() {
    if (!mounted) return;
    Future.delayed(Duration.zero, () {
      showDialog(
        context: context,
        builder: (BuildContext context) {
          return AlertDialog(
            title: Text(
              'Error',
              textAlign: TextAlign.center,
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 20,
                fontWeight: FontWeight.bold,
                color: Color(0xff2d3f69),
              ),
            ),
            content: Text(
              'No se pueden asignar objetivos que no contengan Tareas a Alumnos.\nPor favor, añade alguna tarea al objetivo para que este pueda ser asignado.',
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
                  Navigator.of(context).pop();
                },
                child: Text('Aceptar'),
              ),
            ],
          );
        },
      );
    });
  }

  void _mostrarUsuariosAsignados() async {
    final alumnos = await _fetchAlumnos();

    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }

    final url = Uri.parse(cst.uriObjectivesList);
    final response = await http.get(
      url,
      headers: {
        cst.authHeader: '${cst.authTokenType} $token',
      },
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      final objective = (data as List)
          .firstWhere((o) => o['id'] == widget.objetivo['id'], orElse: () => null);

      if (objective != null && objective['users'] != null) {
        final assignedUserIds = (objective['users'] as List).toSet();

        for (var alumno in alumnos) {
          if (assignedUserIds.contains(alumno['id'])) {
            alumno['asignado'] = true;
          }
        }
      }
    } else {
      throw Exception('Error: Failed to fetch objective data. Status code: ${response.statusCode}');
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
                          var aux = alumno['modificado'] ? false : true;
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
            'Usuarios asignados al objetivo ${widget.objetivo['nombre']} actualizados.',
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

  void _mostrarConfirmacionTareas() {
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
            'Tareas asignadas al objetivo ${widget.objetivo['nombre']} actualizadas.',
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

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Modificar Objetivo',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontWeight: FontWeight.bold,
            color: Colors.white,
          ),
        ),
        centerTitle: true,
        backgroundColor: const Color(0xff2d3f69),
        iconTheme: IconThemeData(
          color: Colors.white,
        ),
        leading: IconButton(
          icon: Icon(Icons.arrow_back),
          onPressed: () {
            Navigator.pop(context, true);
          },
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
            SizedBox(height: 20),
            ElevatedButton(
              onPressed:  _mostrarTareasAsociadas,
              style: ElevatedButton.styleFrom(
                backgroundColor: Color(0xff2d3f69),
                foregroundColor: Colors.white,
              ),
              child: Text('Tareas Asociadas'),
            ),
            SizedBox(height: 10),
            ElevatedButton(
              onPressed: _mostrarUsuariosAsignados,
              style: ElevatedButton.styleFrom(
                backgroundColor: Color(0xff2d3f69),
                foregroundColor: Colors.white,
              ),
              child: Text('Alumnos Asignados'),
            ),
            SizedBox(height: 20),
            ElevatedButton(
              onPressed: () async {
                await _modificarObjetivo();
              },
              style: ElevatedButton.styleFrom(
                backgroundColor: Color(0xff2d3f69),
                foregroundColor: Colors.white,
              ),
              child: Text('Modificar objetivo'),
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

  Future<List<Map<String, dynamic>>> _fetchTareas() async {
    final objetivoId = widget.objetivo['id'];
    final uri = Uri.parse('${cst.uriTasksList}?include_standalone=true&objective_id=$objetivoId');
    final token = await hb.getFromBox(boxName: cst.tokenBoxName, key: cst.accessKey);

    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }

    final response = await http.get(
      uri,
      headers: {
        cst.authHeader: '${cst.authTokenType} $token',
        'Content-Type': 'application/json',
      },
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      return (data['normal_tasks'] as List).map((tarea) {
        return {
          'id': tarea['id'] ?? 0,
          'cabecera': tarea['cabecera'] ?? 'Cabecera no disponible',
          'objective': tarea['objective'] != null ? tarea['objective'] : null,
          'modificado': false,
        };
      }).toList();
    } else {
      throw Exception('Error: Failed to fetch tasks. Status code: ${response.statusCode}');
    }
  }

  void _mostrarTareasAsociadas() async {
    if (!mounted) return;

    final objetivoId = widget.objetivo['id'];
    try {
      final normalTasks = await _fetchTareas();

      showDialog(
        context: context,
        builder: (BuildContext context) {
          return StatefulBuilder(
            builder: (context, setStateDialog) {
              return AlertDialog(
                title: Text(
                  'Tareas Asociadas',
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
                    children: normalTasks.map((tarea) {
                      return CheckboxListTile(
                        title: Text(
                          tarea['cabecera'],
                          style: TextStyle(
                            fontFamily: 'Poppins',
                            fontSize: 16,
                            fontWeight: FontWeight.w300,
                            color: Colors.black,
                          ),
                        ),
                        value: tarea['objective'] != null,
                        activeColor: Color(0xff2d3f69),
                        onChanged: (bool? value) {
                          setStateDialog(() {
                            var aux = tarea['modificado'] ? false : true;
                            tarea['objective'] = value! ? objetivoId : null;
                            tarea['modificado'] = aux;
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
                          await _actualizarTareas(normalTasks, objetivoId);
                          Navigator.of(context).pop(true);
                          _mostrarConfirmacionTareas();
                        },
                        style: ElevatedButton.styleFrom(
                          backgroundColor: const Color(0xff2d3f69),
                          foregroundColor: Colors.white,
                        ),
                        child: Text('Actualizar'),
                      ),
                      TextButton(
                        onPressed: () {
                          Navigator.of(context).pop(true);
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
    } catch (e) {
      print('Error: $e');
    }
  }

  Future<void> _actualizarTareas(List normalTasks, int objetivoId) async {
    final token = await hb.getFromBox(boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }

    final urlAsignar = Uri.parse(cst.uriAddTaskToObjective);
    final urlDesasignar = Uri.parse(cst.uriRemoveTaskFromObjective);

    // Filtrar tareas modificadas
    final tareasModificadas = normalTasks.where((tarea) => tarea['modificado']).toList();
    final tareasAsignadas = tareasModificadas
        .where((tarea) => tarea['objective'] == objetivoId)
        .map((tarea) => tarea['id'])
        .toList();
    final tareasNoAsignadas = tareasModificadas
        .where((tarea) => tarea['objective'] == null)
        .map((tarea) => tarea['id'])
        .toList();

    try {
      // Asignar tareas
      for (var tareaId in tareasAsignadas) {
        final response = await http.post(
          urlAsignar,
          headers: {
            cst.authHeader: '${cst.authTokenType} $token',
            'Content-Type': 'application/json',
          },
          body: jsonEncode({
            'objective_id': objetivoId,
            'task_id': tareaId,
          }),
        );
        if (response.statusCode != 200) {
          throw Exception('Error: Failed to assign task. Status code: ${response.statusCode}');
        }
      }

      // Desasignar tareas
      for (var tareaId in tareasNoAsignadas) {
        final response = await http.post(
          urlDesasignar,
          headers: {
            cst.authHeader: '${cst.authTokenType} $token',
            'Content-Type': 'application/json',
          },
          body: jsonEncode({
            'objective_id': objetivoId,
            'task_id': tareaId,
          }),
        );
        if (response.statusCode != 200) {
          throw Exception('Error: Failed to unassign task. Status code: ${response.statusCode}');
        }
      }
    } catch (e) {
      print('Error: $e');
    }
  }

  Future<void> _modificarObjetivo() async {
    final objetivoId = widget.objetivo['id'];
    if (objetivoId == null) {
      showDialog(
        context: context,
        builder: (BuildContext context) {
          return AlertDialog(
            title: Text('Error'),
            content: Text('ID de objetivo inválido.'),
            actions: [
              TextButton(
                onPressed: () => Navigator.of(context).pop(),
                child: Text('Aceptar'),
              ),
            ],
          );
        },
      );
      return;
    }

    final uri = '${cst.uriModifyObjective}$objetivoId/';
    final nombre = _nombreController.text.trim();
    final descripcion = _descripcionController.text.trim();

    final body = jsonEncode({
      'nombre': nombre,
      'descripcion': descripcion,
    });

    String token = await hb.getFromBox(boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      showDialog(
        context: context,
        builder: (BuildContext context) {
          return AlertDialog(
            title: Text('Error'),
            content: Text('Token de acceso no disponible.'),
            actions: [
              TextButton(
                onPressed: () => Navigator.of(context).pop(),
                child: Text('Aceptar'),
              ),
            ],
          );
        },
      );
      return;
    }

    try {
      final response = await http.patch(
        Uri.parse(uri),
        headers: {
          cst.authHeader: '${cst.authTokenType} $token',
          'Content-Type': 'application/json',
        },
        body: body,
      );

      if (response.statusCode == 200) {
        if (!mounted) return;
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
                'Objetivo modificado correctamente.',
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
      } else {
        // Intentar leer mensaje de error en el body
        String mensaje = 'Error al modificar objetivo. Código: ${response.statusCode}';
        try {
          final resp = jsonDecode(response.body);
          if (resp is Map && resp.containsKey('error')) {
            mensaje = resp['error'].toString();
          }
        } catch (_) {
          // Ignorar
        }

        if (!mounted) return;
        showDialog(
          context: context,
          builder: (BuildContext context) {
            return AlertDialog(
              title: Text('Error'),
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
    } catch (e) {
      if (!mounted) return;
      showDialog(
        context: context,
        builder: (BuildContext context) {
          return AlertDialog(
            title: Text('Error de red'),
            content: Text('No se pudo conectar al servidor: $e'),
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
  }
}

