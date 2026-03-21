import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import '../../constants/constants.dart' as cst;
import '../../api/hivebox/hive_box_api.dart' as hb;
import 'modificarusuario.dart';

class GestionUsuarios extends StatefulWidget {
  @override
  _GestionUsuariosState createState() => _GestionUsuariosState();
}

class _GestionUsuariosState extends State<GestionUsuarios> {
  bool _isLoading = true;
  List<Map<String, dynamic>> _profesores = [];
  List<Map<String, dynamic>> _alumnos = [];

  @override
  void initState() {
    super.initState();
    _fetchUsuarios();
  }

  Future<void> _fetchUsuarios() async {
    try {
      final response = await http.get(
        Uri.parse(cst.uriUserAndProfile),
        headers: {cst.authHeader: '${cst.authTokenType} ${await _getToken()}'},
      );

      if (response.statusCode == 200) {
        final List<dynamic> data = jsonDecode(response.body);
        setState(() {
          _profesores = data
              .where((user) => user['profile']['tipo'] == 1)
              .map((user) => {
            'nombre': user['profile']['nombre'],
            'apellidos': user['profile']['apellidos'],
            'dni': user['profile']['dni_nie_pasaporte'],
            'fecha_nacimiento': user['profile']['fecha_nacimiento'],
            'email': user['email'],
            'hogar': user['profile']['hogar'],
            'tipo': user['profile']['tipo'],
            'id': user['pk'],
          })
              .toList();
          _alumnos = data
              .where((user) => user['profile']['tipo'] == 0)
              .map((user) => {
            'nombre': user['profile']['nombre'],
            'apellidos': user['profile']['apellidos'],
            'dni': user['profile']['dni_nie_pasaporte'],
            'fecha_nacimiento': user['profile']['fecha_nacimiento'],
            'email': user['email'],
            'hogar': user['profile']['hogar'],
            'tipo': user['profile']['tipo'],
            'id': user['pk'],
          })
              .toList();
          _isLoading = false;
        });
      } else {
        throw Exception('Error al obtener los usuarios');
      }
    } catch (e) {
      print(e);
      setState(() {
        _isLoading = false;
      });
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

  void _showUserDetails(BuildContext context, Map<String, dynamic> user) {
    showDialog(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          title: Center(
            child: Text(
              'Datos:',
              style: TextStyle(
                fontFamily: 'Poppins',
                color: Color(0xff2d3f69),
              ),
            ),
          ),
          content: SingleChildScrollView(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Wrap(
                  children: [
                    Text(
                      'Nombre: ',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 16,
                        fontWeight: FontWeight.w400,
                        color: Colors.black,
                      ),
                    ),
                    Text(
                      '${user['nombre']}',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 16,
                        fontWeight: FontWeight.w300,
                        color: Colors.black,
                      ),
                    ),
                  ],
                ),
                SizedBox(height: 10),
                Wrap(
                  children: [
                    Text(
                      'Apellidos: ',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 16,
                        fontWeight: FontWeight.w400,
                        color: Colors.black,
                      ),
                    ),
                    Text(
                      '${user['apellidos']}',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 16,
                        fontWeight: FontWeight.w300,
                        color: Colors.black,
                      ),
                    ),
                  ],
                ),
                SizedBox(height: 10),
                Wrap(
                  children: [
                    Text(
                      'DNI/NIE: ',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 16,
                        fontWeight: FontWeight.w400,
                        color: Colors.black,
                      ),
                    ),
                    Text(
                      '${user['dni']}',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 16,
                        fontWeight: FontWeight.w300,
                        color: Colors.black,
                      ),
                    ),
                  ],
                ),
                SizedBox(height: 10),
                Wrap(
                  children: [
                    Text(
                      'Fecha de nacimiento: ',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 16,
                        fontWeight: FontWeight.w400,
                        color: Colors.black,
                      ),
                    ),
                    Text(
                      '${user['fecha_nacimiento']}',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 16,
                        fontWeight: FontWeight.w300,
                        color: Colors.black,
                      ),
                    ),
                  ],
                ),
                SizedBox(height: 10),
                Wrap(
                  children: [
                    Text(
                      'Email: ',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 16,
                        fontWeight: FontWeight.w400,
                        color: Colors.black,
                      ),
                    ),
                    Text(
                      '${user['email']}',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 16,
                        fontWeight: FontWeight.w300,
                        color: Colors.black,
                      ),
                    ),
                  ],
                ),
                SizedBox(height: 10),
                Wrap(
                  children: [
                    Text(
                      'Hogar: ',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 16,
                        fontWeight: FontWeight.w400,
                        color: Colors.black,
                      ),
                    ),
                    Text(
                      '${user['hogar']}',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 16,
                        fontWeight: FontWeight.w300,
                        color: Colors.black,
                      ),
                    ),
                  ],
                ),
                SizedBox(height: 10),
                Wrap(
                  children: [
                    Text(
                      'Tipo: ',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 16,
                        fontWeight: FontWeight.w400,
                        color: Colors.black,
                      ),
                    ),
                    Text(
                      '${user['tipo'] == 0 ? 'Alumno' : 'Profesor'}',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        fontSize: 16,
                        fontWeight: FontWeight.w300,
                        color: Colors.black,
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
          actions: [
            TextButton(
              onPressed: () {
                Navigator.of(context).pop();
              },
              child: Text(
                'Cerrar',
                style: TextStyle(fontFamily: 'Poppins'),
              ),
            ),
          ],
        );
      },
    );
  }

  Widget _buildExpansionTile(String title, List<Map<String, dynamic>> items) {
    return ExpansionTile(
      title: Text(
        title,
        style: TextStyle(
          fontSize: 18,
          fontFamily: 'Poppins',
          fontWeight: FontWeight.bold,
          color: const Color(0xff2d3f69),
        ),
      ),
      children: items
          .map((item) => ListTile(
        title: Text(
          '${item['nombre']} ${item['apellidos']}',
          style: TextStyle(
            fontSize: 18,
            fontFamily: 'Poppins',
            color: Color(0xff2d3f69),
          ),
        ),
        trailing: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            IconButton(
              icon: Icon(Icons.edit, color: Color(0xff2d3f69)),
              onPressed: () {
                // Si estamos en la sección Profesores, mostrar error directo
                if (title == 'Profesores') {
                  _mostrarError('Los usuarios Profesor solo pueden ser editados por usuarios Administrador.');
                } else {
                  _navigateToEditUser(item);
                }
              },
            ),
            IconButton(
              icon: Icon(Icons.delete, color: Color(0xff2d3f69)),
              onPressed: () {
                // Si estamos en la sección Profesores, mostrar error directo
                if (title == 'Profesores') {
                  _mostrarError('Los usuarios Profesor solo pueden ser eliminados por usuarios Administrador.');
                } else {
                  _showDeleteConfirmation(context, item);
                }
              },
            ),
          ],
        ),
        onTap: () => _showUserDetails(context, item),
      ))
          .toList(),
    );
  }

  Future<void> _navigateToEditUser(Map<String, dynamic> user) async {
    final result = await Navigator.push(
      context,
      MaterialPageRoute(
        builder: (context) => ModificarUsuario(user: user),
      ),
    );

    if (result == true) {
      setState(() {
        _fetchUsuarios(); // Método para recargar la lista
      });
      // Si el usuario editado es un alumno, mostrar popup de éxito
      try {
        if (user['tipo'] == 0) {
          showDialog(
            context: context,
            builder: (BuildContext context) {
              return AlertDialog(
                title: Center(
                  child: Text(
                    'Éxito',
                    style: TextStyle(
                      fontFamily: 'Poppins',
                      fontSize: 20,
                      fontWeight: FontWeight.bold,
                      color: Color(0xff2d3f69),
                    ),
                  ),
                ),
                content: Text(
                  'El usuario se ha editado correctamente.',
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
      } catch (e) {
        // en caso de que user['tipo'] no exista o sea otro tipo, no hacer nada
      }
    }
  }

  void _showDeleteConfirmation(BuildContext context, Map<String, dynamic> user) {
    showDialog(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          title: Text(
            'Confirmación de eliminación',
            style: TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.bold,
              fontFamily: 'Poppins',
              color: Color(0xff2d3f69),
            ),
          ),
          content: Text(
            '¿Estás seguro de que quieres eliminar a ${user['nombre']} ${user['apellidos']}?',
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
                TextButton(
                  onPressed: () async {
                    Navigator.of(context).pop();
                    await _eliminarUsuario(user['id']);
                  },
                  child: Text('Eliminar'),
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

  Future<void> _eliminarUsuario(int userId) async {
    final uri = '${cst.uriDeleteUser}$userId/';
    try {
      final response = await http.delete(
        Uri.parse(uri),
        headers: {
          cst.authHeader: '${cst.authTokenType} ${await _getToken()}',
        },
      );

      if (response.statusCode == 204) {
        setState(() {
          _fetchUsuarios(); // Recarga la lista de usuarios
        });

        // Muestra el pop-up de éxito
        showDialog(
          context: context,
          builder: (BuildContext context) {
            return AlertDialog(
              title: Text(
                'Éxito',
                textAlign: TextAlign.center,
                style: TextStyle(
                fontSize: 18,
                fontWeight: FontWeight.bold,
                fontFamily: 'Poppins',
                color: Color(0xff2d3f69),
            ),
              ),
              content: Text(
                'El usuario se ha eliminado correctamente.',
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
                    Navigator.of(context).pop(); // Cierra el pop-up
                  },
                  child: Text('Aceptar'),
                ),
              ],
            );
          },
        );
      } else {
        final responseBody = jsonDecode(response.body);
        if (responseBody['error'] == 'You cannot delete your own account.') {
          _mostrarError('Error\nNo puedes eliminar tu propio usuario');
        } else if (responseBody['error'] == 'Staff users cannot delete other staff or admin users.') {
          _mostrarError('Los usuarios Profesor solo pueden ser eliminados por usuarios Administrador.');
        } else {
          _mostrarError('Error al eliminar usuario: ${response.body}');
        }
      }
    } catch (e) {
      // Muestra el pop-up de error
      _mostrarError('Error de red: $e');
    }
  }

  void _mostrarError(String mensaje) {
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
            mensaje,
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
                Navigator.of(context).pop(); // Cierra el pop-up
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
          'Gestión de Usuarios',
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
      ),
      body: _isLoading
          ? Center(child: CircularProgressIndicator())
          : Padding(
        padding: const EdgeInsets.all(16.0),
        child: ListView(
          children: <Widget>[
            _buildExpansionTile('Profesores', _profesores),
            _buildExpansionTile('Alumnos', _alumnos),
          ],
        ),
      ),
    );
  }
}